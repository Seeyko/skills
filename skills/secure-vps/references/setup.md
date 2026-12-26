# Les commandes, dans l'ordre

Pour Debian et Ubuntu, en root (ou avec `sudo -i`). Remplace `alice`, `mon-serveur` et les ports par les tiens. Chaque étape finit par sa vérification : ne passe pas à la suivante sans elle. Les raisons sont dans [`../SKILL.md`](../SKILL.md).

## 1. Mettre à jour et installer

```sh
apt update && apt full-upgrade -y
apt install -y ufw fail2ban unattended-upgrades auditd curl
```

Un serveur neuf redémarre ici, avant de porter quoi que ce soit.

## 2. Le compte d'administration

```sh
adduser alice                       # mot de passe long : il sert à sudo, pas à SSH
usermod -aG sudo alice
install -d -m 700 -o alice -g alice /home/alice/.ssh
install -m 600 -o alice -g alice /dev/null /home/alice/.ssh/authorized_keys
nano /home/alice/.ssh/authorized_keys   # une ligne par appareil, avec un commentaire qui le nomme
```

La clé se crée sur l'appareil, avec une phrase de passe (`ssh-keygen -t ed25519`), et n'en sort jamais.

**Vérifie** dans un deuxième terminal : `ssh alice@mon-serveur`, puis `sudo -v`.

## 3. Le réseau privé

Avec Tailscale, installe le paquet depuis le dépôt officiel (tailscale.com/download/linux), puis :

```sh
tailscale up --advertise-tags=tag:prod   # l'étiquette doit exister dans la politique
tailscale ip -4
```

Une étiquette donne à la machine son propre rôle. Sans elle, elle hérite des droits de la personne qui l'a connectée. L'expiration de clé est alors désactivée : retire la machine du réseau le jour où elle ne sert plus.

La politique d'accès dit qui parle à qui. Ici, l'administrateur atteint les deux machines en SSH, et l'agent n'atteint pas la prod :

```json
{
  "tagOwners": {
    "tag:prod": ["autogroup:admin"],
    "tag:agent": ["autogroup:admin"]
  },
  "grants": [
    { "src": ["autogroup:admin"], "dst": ["tag:prod", "tag:agent"], "ip": ["tcp:22"] }
  ]
}
```

Les règles s'additionnent : tant que la règle d'origine « tout le monde vers tout » est là, les autres ne ferment rien. Active la double authentification sur le compte qui sert à se connecter.

**Vérifie** : `ssh alice@<adresse privée>` marche, et l'agent n'atteint pas la prod.

## 4. SSH

Le premier réglage lu gagne, et les fichiers de `sshd_config.d` sont lus par ordre de nom : `00-` passe devant celui de l'hébergeur.

```sh
cat > /etc/ssh/sshd_config.d/00-hardening.conf <<'CONF'
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitEmptyPasswords no
AuthenticationMethods publickey
AllowUsers alice
MaxAuthTries 3
LoginGraceTime 30
X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
LogLevel VERBOSE
CONF
sshd -t && systemctl reload ssh
sshd -T | grep -E '^(permitrootlogin|passwordauthentication|allowusers)'
```

- `AllowTcpForwarding no` coupe aussi les tunnels (`ssh -L`). Garde `local` si tu en utilises un pour joindre une base.
- Une console de secours qui passe par SSH en root demande une exception. Limite-la à l'adresse de la console dans un bloc `Match Address`, jamais pour tous.
- Changer le port réduit le bruit dans les journaux. Ce n'est pas une protection.

**Vérifie** depuis un autre terminal : la clé passe, `ssh root@…` est refusé, `ssh -o PubkeyAuthentication=no …` est refusé.

## 5. Le pare-feu

Programme d'abord le retour arrière, pour ne pas t'enfermer dehors :

```sh
systemd-run --unit=ufw-rollback --on-active=10min /usr/sbin/ufw disable
```

```sh
grep '^IPV6=' /etc/default/ufw          # doit dire IPV6=yes
ufw default deny incoming
ufw default allow outgoing
ufw allow in on tailscale0 comment 'administration'
ufw allow 41641/udp comment 'tailscale, connexion directe'
# Seulement si la machine sert le web :
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 443/udp comment 'HTTP/3'
ufw enable
```

**Vérifie** une nouvelle connexion par le réseau privé, puis annule le retour arrière :

```sh
systemctl stop ufw-rollback.timer
ufw status verbose
```

- Double ce pare-feu par celui de l'hébergeur s'il en a un : il tient même quand une erreur ouvre celui de la machine.
- Derrière un CDN, n'ouvre 80 et 443 qu'à ses plages d'adresses publiées (et tiens-les à jour), ou passe par un tunnel sortant qui n'ouvre aucun port.
- Pour un serveur sensible, filtre aussi les sorties : un intrus a besoin de sortir pour télécharger et pour exfiltrer.

## 6. Docker

Docker écrit ses règles devant celles de `ufw`. La seule chaîne lue avant les siennes est `DOCKER-USER`. Ce script y ferme tout, sauf les ports voulus :

```sh
cat > /usr/local/sbin/docker-public-ports.sh <<'SH'
#!/bin/sh
# Ports des conteneurs joignables depuis Internet. Tout le reste est jeté.
set -eu
TCP="80 443"
UDP="443"
WAN=$(ip route show default | awk '{print $5; exit}')
[ -n "$WAN" ] || { echo "interface publique introuvable" >&2; exit 1; }
for ipt in iptables ip6tables; do
  $ipt -n -L DOCKER-USER >/dev/null 2>&1 || { echo "$ipt : pas de chaîne DOCKER-USER" >&2; continue; }
  $ipt -N PUBLIC-IN 2>/dev/null || $ipt -F PUBLIC-IN
  $ipt -A PUBLIC-IN -m conntrack --ctstate RELATED,ESTABLISHED -j RETURN
  for p in $TCP; do $ipt -A PUBLIC-IN -p tcp -m conntrack --ctorigdstport "$p" -j RETURN; done
  for p in $UDP; do $ipt -A PUBLIC-IN -p udp -m conntrack --ctorigdstport "$p" -j RETURN; done
  $ipt -A PUBLIC-IN -j DROP
  $ipt -C DOCKER-USER -i "$WAN" -j PUBLIC-IN 2>/dev/null || $ipt -I DOCKER-USER 1 -i "$WAN" -j PUBLIC-IN
done
SH
chmod 755 /usr/local/sbin/docker-public-ports.sh

cat > /etc/systemd/system/docker-public-ports.service <<'UNIT'
[Unit]
Description=Ferme les ports Docker non voulus
After=docker.service
Requires=docker.service
PartOf=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/local/sbin/docker-public-ports.sh

[Install]
WantedBy=docker.service
UNIT
systemctl daemon-reload && systemctl enable --now docker-public-ports.service
iptables -S PUBLIC-IN
```

- Le port comparé est celui que le visiteur demande, pas celui du conteneur.
- Ce script suppose que Docker utilise `iptables`. Avec son mode `nftables`, `DOCKER-USER` n'existe pas : écris une table à part, d'après la doc de Docker.
- Un serveur qui ne sert rien au public vide `TCP` et `UDP`.

**Vérifie** depuis une machine hors du réseau privé, avec un conteneur d'essai :

```sh
docker run --rm -d --name essai -p 18080:80 nginx:alpine   # sur le serveur
curl -m 5 http://<adresse publique>:18080                  # d'ailleurs : doit échouer
docker rm -f essai
```

### Un service bien enfermé

```yaml
services:
  app:
    image: exemple/app:1.4.2        # une version précise, jamais latest
    user: "1000:1000"
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    mem_limit: 512m
    pids_limit: 200
    networks: [web, data]           # aucun « ports: » : seul le proxy publie
  db:
    image: postgres:17
    mem_limit: 1g
    security_opt: ["no-new-privileges:true"]
    networks: [data]
    volumes: ["db:/var/lib/postgresql/data"]
networks:
  web: { external: true }           # partagé avec le proxy
  data: { internal: true }          # sans sortie vers Internet
volumes:
  db:
```

- Retire les droits un par un et regarde ce qui casse : une image qui démarre en root a parfois besoin d'une ou deux capacités, pas de toutes.
- Un port utile sur la machine seulement s'écrit `127.0.0.1:5432:5432`.
- Tous les services branchés sur le réseau du proxy se voient entre eux. Pour des projets qui ne se font pas confiance, un réseau de proxy par projet.
- Un proxy ou un panneau qui lit le socket Docker peut prendre la machine. Mets un proxy de socket filtrant devant, et le panneau sur le réseau privé.

## 7. Un agent ou un runner de CI

```sh
adduser --disabled-password --gecos '' agent    # ni sudo, ni docker
chmod 750 /home/alice
sudo -u agent sudo -n true                      # doit échouer
sudo -u agent docker ps                         # doit échouer
```

- S'il a besoin d'une seule commande root, écris cette commande exacte dans `/etc/sudoers.d/agent` (avec `visudo -f`), vers un script que seul root peut modifier.
- S'il doit construire des images, donne-lui Docker sans root (« rootless »), pas le groupe `docker`.
- Ses jetons sont à lui, limités à un dépôt ou un service, et datés.

## 8. Les correctifs

```sh
cat > /etc/apt/apt.conf.d/20auto-upgrades <<'CONF'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
CONF
cat > /etc/apt/apt.conf.d/52unattended-upgrades-local <<'CONF'
Unattended-Upgrade::Remove-Unused-Kernel-Packages "true";
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-Time "04:30";
CONF
unattended-upgrade --dry-run --debug | tail -5
```

Si un redémarrage seul la nuit est inacceptable, mets `"false"` et une alerte sur `/var/run/reboot-required`. Les images Docker et ce qui est installé hors d'`apt` ne sont pas couverts : il leur faut leur propre rendez-vous.

## 9. Le noyau

```sh
cat > /etc/sysctl.d/99-hardening.conf <<'CONF'
kernel.kptr_restrict = 2
kernel.dmesg_restrict = 1
kernel.unprivileged_bpf_disabled = 1
kernel.yama.ptrace_scope = 1
net.core.bpf_jit_harden = 2
net.ipv4.tcp_syncookies = 1
net.ipv4.conf.all.rp_filter = 2
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.default.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv6.conf.default.accept_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv6.conf.all.accept_source_route = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.default.send_redirects = 0
CONF
sysctl --system >/dev/null && sysctl kernel.kptr_restrict net.ipv4.conf.all.accept_redirects
```

Ne mets pas `net.ipv4.ip_forward = 0` : Docker en a besoin.

## 10. Bannir et tracer

```sh
cat > /etc/fail2ban/jail.local <<'CONF'
[DEFAULT]
backend = systemd
banaction = ufw
bantime = 1h
findtime = 10m
maxretry = 4

[sshd]
enabled = true
CONF
systemctl enable fail2ban && systemctl restart fail2ban && fail2ban-client status sshd

cat > /etc/audit/rules.d/50-hardening.rules <<'CONF'
-w /etc/passwd -p wa -k identity
-w /etc/shadow -p wa -k identity
-w /etc/group -p wa -k identity
-w /etc/sudoers -p wa -k privilege
-w /etc/sudoers.d/ -p wa -k privilege
-w /etc/ssh/ -p wa -k ssh
-w /root/.ssh/ -p wa -k ssh
-w /home/alice/.ssh/ -p wa -k ssh
-w /etc/ufw/ -p wa -k firewall
-w /etc/systemd/system/ -p wa -k persistence
-w /etc/cron.d/ -p wa -k persistence
CONF
augenrules --load && auditctl -l
```

Lire ensuite : `ausearch -k ssh -ts today`. Envoie ces journaux hors de la machine, et branche une alerte sur ce qui compte. Sans personne pour la lire, une trace ne sert qu'à l'enquête.

## 11. Les sauvegardes

Avec `restic`, vers un stockage hors de la machine et chez un autre fournisseur :

```sh
install -m 600 /dev/null /root/restic.env      # adresse du dépôt, identifiants, mot de passe
set -a; . /root/restic.env; set +a
restic init                                    # une seule fois
restic backup /srv/data /srv/dumps
restic snapshots
```

- Une base se sauvegarde par son export (`pg_dump -Fc`), pas en copiant ses fichiers pendant qu'elle tourne.
- Le serveur doit pouvoir ajouter, pas effacer : active le versionnement ou le verrouillage du stockage, et fais le ménage depuis une autre machine.
- Le mot de passe du dépôt vit aussi ailleurs, dans un gestionnaire de mots de passe. Sans lui, la sauvegarde est perdue avec la machine.

**Vérifie** : restaure dans une base jetable, compte les lignes, et programme cet essai. Une alerte part quand la sauvegarde *n'a pas* tourné.

## 12. Chez l'hébergeur

- Double authentification, codes de secours hors ligne, le moins de personnes possible.
- L'agent invité de l'hébergeur peut exécuter des commandes en root sans passer par SSH. Garde-le si la console en dépend, en le sachant.
- Les clés d'API de l'hébergeur valent la machine : pas sur la machine.

## 13. La preuve

Depuis une machine **hors** du réseau privé, sur ta propre machine seulement :

```sh
nmap -Pn -p- <adresse IPv4>
nmap -Pn -6 -p- <adresse IPv6>
```

Puis l'audit, depuis le dossier de ce fichier :

```sh
ssh mon-serveur 'sudo -n bash -s' < audit.sh
```

Si `sudo` demande un mot de passe, copie le script sur le serveur et lance-le là-bas : `sudo bash audit.sh`. Enfin, redémarre et rejoue les deux.
