#!/bin/sh
# Front page for invaders.now. BusyBox httpd runs this for / because the
# docroot has no index.html. Browsers ask for text/html and get the
# page; everything else (curl, wget, sh -c "$(curl ...)") gets the game.
# Both are read in place, so there is still one copy of the script.
game=/usr/local/games/sh_invaders.sh
page=/usr/local/share/sh-invaders/index.html
url=https://invaders.now/

# Point plain HTTP at TLS. stunnel terminates TLS and is the only thing
# that ever connects to 127.0.0.1:8080, so a request from anywhere else
# came in on port 80. (REMOTE_ADDR is the peer address, not a header, so
# a client cannot claim to be stunnel.) An empty one means httpd could
# not read the peer: serve rather than risk a redirect loop.
case ${REMOTE_ADDR-} in
  ''|127.0.0.1|::1) ;;
  *)
    printf 'Status: 301 Moved Permanently\r\n'
    printf 'Location: %s\r\n' "$url"
    printf 'Content-Length: 0\r\n'
    printf '\r\n'
    exit 0
    ;;
esac

case ${HTTP_ACCEPT-} in
  *text/html*)
    file=$page
    type='text/html; charset=utf-8'
    ;;
  *)
    file=$game
    type='text/plain; charset=utf-8'
    ;;
esac

size=$(wc -c <"$file") || exit 1
printf 'Content-Type: %s\r\n' "$type"
printf 'Content-Length: %d\r\n' "$size"
# Same URL, two bodies: caches must key on Accept.
printf 'Vary: Accept\r\n'
# One year of HTTPS for this browser. Browsers ignore it when it comes
# over plain HTTP, where the redirect above sends them, so send it always.
# No includeSubDomains: www.invaders.now is somebody else's server.
printf 'Strict-Transport-Security: max-age=31536000\r\n'
printf '\r\n'

[ "${REQUEST_METHOD-}" = HEAD ] && exit 0
exec cat "$file"