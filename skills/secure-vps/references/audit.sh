#!/usr/bin/env bash
# Contrôle un serveur Debian ou Ubuntu. LECTURE SEULE : ne change rien.
#   ssh mon-serveur 'sudo bash -s' < audit.sh
# Sans root, les points illisibles sortent en « ?? » : non vérifié, pas bon.
# La sortie décrit une vraie machine : garde-la privée.
set -u
export LC_ALL=C PATH="$PATH:/usr/sbin:/sbin"
ok()  { printf 'OK  %s\n' "$*"; }
bad() { printf '!!  %s\n' "$*"; }
unk() { printf '??  %s\n' "$*"; }
has() { command -v "$1" >/dev/null 2>&1; }
title() { printf '\n== %s\n' "$*"; }
root=0; [ "$(id -u)" = 0 ] && root=1

title "SSH"
if [ $root = 1 ] && conf=$(sshd -T 2>/dev/null); then
  want() {
    local v; v=$(awk -v k="$1" '$1==k{print $2; exit}' <<<"$conf")
    case " $2 " in *" $v "*) ok "$1 = $v" ;; *) bad "$1 = $v (attendu : $2)" ;; esac
  }
  want permitrootlogin no
  want passwordauthentication no
  want kbdinteractiveauthentication no
  want permitemptypasswords no
  want x11forwarding no
  grep -qi '^[[:space:]]*Match' /etc/ssh/sshd_config /etc/ssh/sshd_config.d/*.conf 2>/dev/null &&
    bad "un bloc Match pose des exceptions que ce contrôle ne lit pas : relis-le"
else
  unk "configuration SSH effective (demande root)"
fi

title "Comptes"
awk -F: '$3==0 && $1!="root"{print $1}' /etc/passwd | grep -q . && bad "un autre compte que root a l'uid 0" || ok "root est le seul uid 0"
for g in sudo docker; do
  m=$(getent group "$g" | cut -d: -f4)
  [ -z "$m" ] && ok "groupe $g vide" || bad "groupe $g = $m : ces comptes peuvent devenir root, est-ce voulu ?"
done
if [ $root = 1 ]; then
  grep -rhsE '^[^#]*NOPASSWD' /etc/sudoers /etc/sudoers.d | grep -q . && bad "sudo sans mot de passe présent dans sudoers" || ok "pas de sudo sans mot de passe"
  while IFS=: read -r u _ _ _ _ h _; do
    [ -s "$h/.ssh/authorized_keys" ] && printf '    %s : %s clé(s) SSH, reconnais-tu chacune ?\n' "$u" "$(grep -cvE '^[[:space:]]*(#|$)' "$h/.ssh/authorized_keys")"
  done </etc/passwd
else
  unk "sudoers et clés autorisées (demande root)"
fi

title "Ports en écoute hors de la machine"
ss -tulnH | awk '{print $1, $5}' | grep -vE ' (127\.|\[::1\])' | sort -u | sed 's/^/    /'
echo "    Ce que la machine écoute n'est pas ce qu'Internet atteint : scanne depuis l'extérieur."

title "Pare-feu"
if [ $root = 1 ]; then
  if has ufw && ufw status | grep -q '^Status: active'; then
    ok "ufw actif"
    ufw status verbose | grep -q 'deny (incoming)' && ok "entrées refusées par défaut" || bad "entrées non refusées par défaut"
    grep -q '^IPV6=yes' /etc/default/ufw && ok "IPv6 couvert" || bad "ufw ne couvre pas IPv6"
  elif has nft && nft list ruleset | grep -q 'hook input.*policy drop'; then
    ok "nftables refuse les entrées par défaut"
  else
    bad "aucun pare-feu qui refuse par défaut"
  fi
else
  unk "pare-feu (demande root)"
fi

title "Docker"
if ! has docker; then
  ok "Docker absent"
elif ! docker info >/dev/null 2>&1; then
  unk "Docker (demande root)"
else
  if [ $root = 1 ]; then
    iptables -S 2>/dev/null | grep -qE '^-A (DOCKER-USER|PUBLIC-IN) .*-j DROP' && ok "DOCKER-USER filtre les ports publiés" || bad "rien ne filtre les ports publiés par Docker"
  else
    unk "chaîne DOCKER-USER (demande root)"
  fi
  docker ps --format '{{.Names}} {{.Ports}}' | grep -E '(0\.0\.0\.0|\[::\]):' | sed 's/^/    publié partout : /'
  ids=$(docker ps -q)
  [ -n "$ids" ] && docker inspect -f '{{.Name}}|{{.Config.User}}|{{.HostConfig.Privileged}}|{{.HostConfig.Memory}}|{{.HostConfig.NetworkMode}}|{{range .Mounts}}{{.Source}} {{end}}|{{.HostConfig.SecurityOpt}}' $ids |
  while IFS='|' read -r n u p m net mounts sec; do
    w=""
    case "$u" in ""|0|0:*|root|root:*) w="$w root;" ;; esac
    [ "$p" = true ] && w="$w PRIVILÉGIÉ;"
    [ "$m" = 0 ] && w="$w sans limite mémoire;"
    [ "$net" = host ] && w="$w réseau de l'hôte;"
    case "$mounts" in *docker.sock*) w="$w SOCKET DOCKER;" ;; esac
    case "$sec" in *no-new-privileges*) ;; *) w="$w sans no-new-privileges;" ;; esac
    [ -z "$w" ] && ok "conteneur ${n#/}" || bad "conteneur ${n#/} :$w"
  done
fi

title "Mises à jour"
apt-config dump 2>/dev/null | grep -q 'APT::Periodic::Unattended-Upgrade "1"' && ok "correctifs automatiques" || bad "pas de correctifs automatiques"
[ -e /var/run/reboot-required ] && bad "redémarrage en attente : des correctifs installés ne sont pas actifs" || ok "aucun redémarrage en attente"

title "Noyau"
while read -r k v; do
  c=$(sysctl -n "$k" 2>/dev/null)
  case ",$v," in *",$c,"*) ok "$k = $c" ;; *) bad "$k = $c (attendu : $v)" ;; esac
done <<'LIST'
kernel.kptr_restrict 1,2
kernel.dmesg_restrict 1
kernel.unprivileged_bpf_disabled 1,2
kernel.yama.ptrace_scope 1,2,3
net.ipv4.tcp_syncookies 1
net.ipv4.conf.all.accept_redirects 0
net.ipv4.conf.all.send_redirects 0
net.ipv6.conf.all.accept_redirects 0
LIST

title "Traces et services"
for s in auditd fail2ban; do
  systemctl is-active --quiet "$s" && ok "$s actif" || bad "$s inactif"
done
[ "$(timedatectl show -p NTPSynchronized --value 2>/dev/null)" = yes ] && ok "horloge synchronisée" || bad "horloge non synchronisée"
f=$(systemctl --failed --no-legend --plain | awk '{print $1}' | xargs)
[ -z "$f" ] && ok "aucun service en échec" || bad "services en échec : $f"
d=$(df --output=pcent / | tail -1 | tr -dc 0-9)
[ "$d" -lt 85 ] && ok "disque à $d %" || bad "disque à $d %"

title "Hors de portée de ce script"
echo "    Scan externe, sauvegarde restaurée, 2FA chez l'hébergeur, règles du réseau privé."
exit 0
