#!/usr/bin/env bash
set -Eeuo pipefail

fail() { printf 'REMOTE ERROR: %s\n' "$*" >&2; exit 1; }
log() { printf '\n[deploy] %s\n' "$*"; }
root() { sudo -n "$@"; }
DEPLOY_RUN_SEED="${DEPLOY_RUN_SEED:-false}"

preflight() {
# Strict inputs: the local wrapper validates these as well.
: "${DEPLOY_DOMAIN:?}"
: "${DEPLOY_GIT_URL:?}"
: "${DEPLOY_APP_DIR:?}"
: "${DEPLOY_DB_NAME:?}"
: "${DEPLOY_DB_USER:?}"
: "${DEPLOY_TARGET_SHA:?}"
: "${DEPLOY_MODE:?}"
: "${DEPLOY_PHP_VERSION:?}"
[[ "$DEPLOY_TARGET_SHA" =~ ^[0-9a-f]{40}$ ]] || fail 'Invalid commit hash'
[[ "$DEPLOY_DOMAIN" =~ ^[a-z0-9.-]+$ ]] || fail 'Invalid domain'
[[ "$DEPLOY_DB_NAME" =~ ^[a-z_][a-z0-9_]{0,62}$ ]] || fail 'Invalid DB name'
[[ "$DEPLOY_DB_USER" =~ ^[a-z_][a-z0-9_]{0,62}$ ]] || fail 'Invalid DB user'
[[ "$DEPLOY_MODE" == initial || "$DEPLOY_MODE" == release ]] || fail 'Unknown mode'
[[ "$DEPLOY_RUN_SEED" == true || "$DEPLOY_RUN_SEED" == false ]] || fail 'DEPLOY_RUN_SEED must be true or false'

# Non-root with passwordless sudo is mandatory for unattended package setup,
# while Git/Composer/NPM run as the unprivileged SSH account.
[[ "$(id -u)" -ne 0 ]] || fail 'Connect as a non-root sudo user, not root'
sudo -n true || fail 'The SSH user needs passwordless sudo (see README)'
command -v flock >/dev/null || fail 'flock not available'
SITE_ID="${DEPLOY_DOMAIN//[.-]/_}"
[[ "${#SITE_ID}" -lt 54 ]] || fail 'Domain too long for service names'
LOCK_FILE="/tmp/autoshop-deploy-${SITE_ID}.lock"
exec 9>"$LOCK_FILE"
flock -n 9 || fail 'Another deployment is currently running'

[[ "$DEPLOY_GIT_URL" =~ ^git@github\.com:[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\.git$ ]] || fail 'Standard github.com SSH URL required'
[[ "${DEPLOY_GIT_SSH_KEY:-}" =~ ^/[A-Za-z0-9_./-]+$ ]] && [[ -r "$DEPLOY_GIT_SSH_KEY" ]] || fail 'Set DEPLOY_GIT_SSH_KEY to the dedicated server-side read-only deploy key'
export GIT_SSH_COMMAND="ssh -F /dev/null -i $DEPLOY_GIT_SSH_KEY -o BatchMode=yes -o StrictHostKeyChecking=yes -o IdentitiesOnly=yes -o ForwardAgent=no"
export COMPOSER_NO_INTERACTION=1
export GIT_TERMINAL_PROMPT=0
PHP="/usr/bin/php${DEPLOY_PHP_VERSION}"
PHP_FPM="php${DEPLOY_PHP_VERSION}-fpm"

[[ "$DEPLOY_APP_DIR" =~ ^/(var/www|srv/www)/[A-Za-z0-9_./-]+$ && "$DEPLOY_APP_DIR" != *..* ]] || fail 'Unsafe app directory'
[[ "$DEPLOY_PHP_VERSION" =~ ^8\.[345]$ ]] || fail 'Unsupported PHP version'
}

set_env() {
  local key="$1" value="$2" file="$3"
  [[ "$key" =~ ^[A-Z_]+$ ]] || fail 'Unsafe env key'
  [[ "$value" != *$'\n'* && "$value" != *$'\r'* && "$value" != *'|'* ]] || fail 'Unsafe env value'
  if grep -qE "^${key}=" "$file"; then
    sed -i "s|^${key}=.*|${key}=${value}|" "$file"
  else
    printf '%s=%s\n' "$key" "$value" >> "$file"
  fi
}

bootstrap() {
  log 'Checking Ubuntu release and installing OS packages'
  # shellcheck disable=SC1091
  . /etc/os-release
  [[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 ]] || fail 'initial supports Ubuntu 24.04 LTS only'
  root env DEBIAN_FRONTEND=noninteractive apt-get update -y
  if [[ "$DEPLOY_OS_UPGRADE" == true ]]; then
    log 'Upgrading installed Ubuntu packages (no release upgrade/reboot)'
    root env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get upgrade -y
  fi
  root env DEBIAN_FRONTEND=noninteractive apt-get install -y \
    ca-certificates curl gnupg git unzip zip acl openssl nginx postgresql postgresql-contrib \
    certbot python3-certbot-nginx python3 composer cron \
    "php${DEPLOY_PHP_VERSION}-cli" "php${DEPLOY_PHP_VERSION}-fpm" \
    "php${DEPLOY_PHP_VERSION}-pgsql" "php${DEPLOY_PHP_VERSION}-mbstring" \
    "php${DEPLOY_PHP_VERSION}-xml" "php${DEPLOY_PHP_VERSION}-curl" \
    "php${DEPLOY_PHP_VERSION}-zip" "php${DEPLOY_PHP_VERSION}-bcmath" \
    "php${DEPLOY_PHP_VERSION}-intl" "php${DEPLOY_PHP_VERSION}-gd" \
    "php${DEPLOY_PHP_VERSION}-opcache" "php${DEPLOY_PHP_VERSION}-redis"

  if [[ "$DEPLOY_INSTALL_REDIS" == true ]]; then
    root env DEBIAN_FRONTEND=noninteractive apt-get install -y redis-server
    root systemctl enable --now redis-server
  fi

  if ! command -v node >/dev/null || [[ "$(node -p 'process.versions.node.split(".")[0]')" != "$DEPLOY_NODE_MAJOR" ]]; then
    log 'Installing Node.js 22 from signed NodeSource repository'
    curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key \
      | root gpg --dearmor --yes -o /usr/share/keyrings/nodesource.gpg
    root chmod 0644 /usr/share/keyrings/nodesource.gpg
    local arch
    arch="$(dpkg --print-architecture)"
    [[ "$arch" == amd64 || "$arch" == arm64 ]] || fail 'Node.js NodeSource repo requires amd64/arm64'
    printf 'Types: deb\nURIs: https://deb.nodesource.com/node_22.x\nSuites: nodistro\nComponents: main\nArchitectures: %s\nSigned-By: /usr/share/keyrings/nodesource.gpg\n' "$arch" \
      | root tee /etc/apt/sources.list.d/nodesource.sources >/dev/null
    root env DEBIAN_FRONTEND=noninteractive apt-get update -y
    root env DEBIAN_FRONTEND=noninteractive apt-get install -y nodejs
  fi
  [[ "$(node -p 'process.versions.node.split(".")[0]')" == 22 ]] || fail 'Node.js major 22 required'
  root systemctl enable --now nginx postgresql "$PHP_FPM" cron
}

clone_if_missing() {
  if [[ -e "$DEPLOY_APP_DIR" ]]; then
    [[ -d "$DEPLOY_APP_DIR/.git" ]] || fail "App path exists but is not a repository: $DEPLOY_APP_DIR"
  else
    log "Cloning repository to $DEPLOY_APP_DIR"
    root mkdir -p "$(dirname "$DEPLOY_APP_DIR")"
    # Only the site path is owned by the SSH user; never chown /var/www globally.
    root install -d -m 0755 -o "$(id -un)" -g www-data "$DEPLOY_APP_DIR"
    git clone --branch main --single-branch "$DEPLOY_GIT_URL" "$DEPLOY_APP_DIR"
  fi
}

configure_database_and_env() {
  local file="$DEPLOY_APP_DIR/.env"
  if [[ -f "$file" ]]; then
    log 'Existing application .env preserved'
    return
  fi
  [[ -f "$DEPLOY_APP_DIR/.env.example" ]] || fail 'Missing .env.example in repository'
  log 'Creating PostgreSQL role and database (credentials remain on VPS)'
  # Refuse to overwrite or seize existing PostgreSQL entities.
  if root -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='${DEPLOY_DB_USER}'" | grep -q 1; then
    fail "PostgreSQL role ${DEPLOY_DB_USER} already exists, but application .env is missing; inspect manually"
  fi
  if root -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname='${DEPLOY_DB_NAME}'" | grep -q 1; then
    fail "PostgreSQL database ${DEPLOY_DB_NAME} already exists; inspect manually"
  fi
  local password
  password="$(openssl rand -hex 24)"
  printf 'CREATE ROLE "%s" LOGIN PASSWORD '\''%s'\'';\n' "$DEPLOY_DB_USER" "$password" \
    | root -u postgres psql -v ON_ERROR_STOP=1
  printf 'CREATE DATABASE "%s" OWNER "%s";\n' "$DEPLOY_DB_NAME" "$DEPLOY_DB_USER" \
    | root -u postgres psql -v ON_ERROR_STOP=1

  cp "$DEPLOY_APP_DIR/.env.example" "$file"
  chmod 0640 "$file"
  set_env APP_ENV production "$file"
  set_env APP_DEBUG false "$file"
  set_env APP_URL "http://${DEPLOY_DOMAIN}" "$file"
  set_env DB_CONNECTION pgsql "$file"
  set_env DB_HOST 127.0.0.1 "$file"
  set_env DB_PORT 5432 "$file"
  set_env DB_DATABASE "$DEPLOY_DB_NAME" "$file"
  set_env DB_USERNAME "$DEPLOY_DB_USER" "$file"
  set_env DB_PASSWORD "$password" "$file"
  # Do not alter APP_KEY later; it protects encrypted data and sessions.
}

configure_nginx() {
  local config="/etc/nginx/sites-available/${DEPLOY_DOMAIN}"
  if root test -e "$config" && ! root grep -q '# Managed by autoshop-deploy' "$config"; then
    fail "Nginx site exists but is unmanaged: $config"
  fi
  if root test -e "$config"; then
    log 'Updating Laravel compatibility locations while preserving existing TLS settings'
    root cp "$config" "$config.pre-laravel-routing"
    root python3 - "$config" <<'PYTHON'
import pathlib, re, sys
path = pathlib.Path(sys.argv[1])
text = path.read_text()
if 'location = /capi.php' not in text:
    text = text.replace('    location / {', '    location = /capi.php {\n        client_max_body_size 4k;\n        try_files /__laravel_only__ /index.php?$query_string;\n    }\n    location / {', 1)
text = re.sub(r'location = /robots\.txt \{[^}]*\}', 'location = /robots.txt { try_files $uri /index.php?$query_string; access_log off; log_not_found off; }', text)
path.write_text(text)
PYTHON
    if ! root nginx -t; then
      root cp "$config.pre-laravel-routing" "$config"
      fail 'Nginx validation failed; previous config restored'
    fi
    root systemctl reload nginx
    return
  fi
  log 'Configuring nginx + PHP-FPM'
  local names="$DEPLOY_DOMAIN"
  if [[ "$DEPLOY_ENABLE_WWW" == true ]]; then names+=" www.$DEPLOY_DOMAIN"; fi
  root tee "$config" >/dev/null <<NGINX
# Managed by autoshop-deploy. Manual modifications may be overwritten on initial.
server {
    listen 80;
    listen [::]:80;
    server_name $names;
    root $DEPLOY_APP_DIR/public;
    index index.php;
    charset utf-8;
    client_max_body_size 25M;

    location / {
        try_files \$uri \$uri/ /index.php?\$query_string;
    }
    location = /favicon.ico { access_log off; log_not_found off; }
    location = /robots.txt { try_files \$uri /index.php?\$query_string; access_log off; log_not_found off; }
    location = /capi.php {
        client_max_body_size 4k;
        try_files /__laravel_only__ /index.php?\$query_string;
    }
    location ~ ^/index\\.php(/|\$) {
        fastcgi_pass unix:/run/php/php${DEPLOY_PHP_VERSION}-fpm.sock;
        fastcgi_param SCRIPT_FILENAME \$realpath_root\$fastcgi_script_name;
        include fastcgi_params;
        internal;
    }
    location ~ \\.php\$ { return 404; }
    location ~ /\\.(?!well-known).* { deny all; }
}
NGINX
  root ln -sfn "$config" "/etc/nginx/sites-enabled/${DEPLOY_DOMAIN}"
  root nginx -t
  root systemctl reload nginx
}

set_permissions() {
  # The SSH deploy user owns code; FPM can write only runtime directories.
  local deploy_user
  deploy_user="$(id -un)"
  root chown "$deploy_user:www-data" "$DEPLOY_APP_DIR"
  mkdir -p "$DEPLOY_APP_DIR/storage" "$DEPLOY_APP_DIR/bootstrap/cache"
  root chgrp -R www-data "$DEPLOY_APP_DIR/storage" "$DEPLOY_APP_DIR/bootstrap/cache"
  root chmod -R g+rwX "$DEPLOY_APP_DIR/storage" "$DEPLOY_APP_DIR/bootstrap/cache"
  root find "$DEPLOY_APP_DIR/storage" "$DEPLOY_APP_DIR/bootstrap/cache" -type d -exec chmod g+s {} +
  root setfacl -R -m "u:www-data:rwX,u:$deploy_user:rwX" "$DEPLOY_APP_DIR/storage" "$DEPLOY_APP_DIR/bootstrap/cache"
  root setfacl -R -d -m "u:www-data:rwX,u:$deploy_user:rwX" "$DEPLOY_APP_DIR/storage" "$DEPLOY_APP_DIR/bootstrap/cache"
  if [[ -f "$DEPLOY_APP_DIR/.env" ]]; then
    root chown "$(id -un):www-data" "$DEPLOY_APP_DIR/.env"
    chmod 0640 "$DEPLOY_APP_DIR/.env"
  fi
}

configure_background_services() {
  if [[ "$DEPLOY_QUEUE_WORKER" == true ]]; then
    log 'Configuring systemd queue worker'
    root tee "/etc/systemd/system/${SITE_ID}-queue.service" >/dev/null <<UNIT
[Unit]
Description=${DEPLOY_DOMAIN} Laravel queue worker
After=network.target postgresql.service

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=${DEPLOY_APP_DIR}
ExecStart=${PHP} artisan queue:work --sleep=3 --tries=3 --timeout=90
Restart=always
RestartSec=5
TimeoutStopSec=120

[Install]
WantedBy=multi-user.target
UNIT
    root systemctl daemon-reload
    root systemctl enable --now "${SITE_ID}-queue.service"
  fi
  if [[ "$DEPLOY_SCHEDULER" == true ]]; then
    log 'Configuring Laravel scheduler (every minute)'
    printf '* * * * * www-data cd %s && %s artisan schedule:run > /dev/null 2>&1\n' "$DEPLOY_APP_DIR" "$PHP" \
      | root tee "/etc/cron.d/${SITE_ID}-scheduler" >/dev/null
    root chmod 0644 "/etc/cron.d/${SITE_ID}-scheduler"
  fi
}

configure_tls() {
  if [[ "$DEPLOY_ENABLE_TLS" != true ]]; then
    log 'TLS disabled in deployment config'
    return
  fi
  log 'Requesting/updating Lets Encrypt certificate (DNS and ports 80/443 must be ready)'
  local args=(--nginx --non-interactive --agree-tos --redirect
              --email "$DEPLOY_CERTBOT_EMAIL" -d "$DEPLOY_DOMAIN")
  if [[ "$DEPLOY_ENABLE_WWW" == true ]]; then args+=(-d "www.$DEPLOY_DOMAIN"); fi
  root certbot "${args[@]}"
  root nginx -t
  root systemctl reload nginx
  # Update APP_URL only after certificate issuance succeeded.
  set_env APP_URL "https://${DEPLOY_DOMAIN}" "$DEPLOY_APP_DIR/.env"
  "$PHP" artisan config:cache
  "$PHP" artisan app:integrations:check
  if [[ "$DEPLOY_QUEUE_WORKER" == true ]]; then
    "$PHP" artisan queue:restart
    root systemctl restart "${SITE_ID}-queue.service"
  fi
}

ensure_remote_git_consistency() {
  [[ -d "$DEPLOY_APP_DIR/.git" ]] || fail "No app repository on server. Run './deploy initial' first"
  cd "$DEPLOY_APP_DIR"
  [[ -z "$(git status --porcelain --untracked-files=normal)" ]] \
    || fail 'Remote repository has uncommitted changes; deployment aborted'
  [[ "$(git branch --show-current)" == main ]] || fail 'Server must already be on main; no automatic branch switch is allowed'
  local current_url
  current_url="$(git remote get-url origin)"
  [[ "$current_url" == "$DEPLOY_GIT_URL" ]] || fail 'Remote repository origin differs from DEPLOY_GIT_URL'
  git fetch origin main
  local server_origin_sha local_sha
  server_origin_sha="$(git rev-parse refs/remotes/origin/main)"
  [[ "$server_origin_sha" == "$DEPLOY_TARGET_SHA" ]] \
    || fail "Remote origin/main changed since local preflight (remote $server_origin_sha; expected $DEPLOY_TARGET_SHA)"
  local_sha="$(git rev-parse HEAD)"
  REMOTE_NEEDS_PULL=false
  if [[ "$local_sha" != "$server_origin_sha" ]]; then
    git merge-base --is-ancestor "$local_sha" "$server_origin_sha" \
      || fail 'Server HEAD diverged from origin/main; refusing destructive reset'
    REMOTE_NEEDS_PULL=true
  else
    log 'Server main already at target commit'
  fi
}

release() {
  log "Deploying ${DEPLOY_TARGET_SHA}"
  cd "$DEPLOY_APP_DIR"
  # Fail early if composer / node / environment is missing; no guessing and no
  # destructive overwrites of the production .env.
  local composer_binary
  composer_binary="$(type -P composer)" || fail 'Composer not installed; run initial'
  command -v npm >/dev/null || fail 'NPM not installed; run initial'
  [[ -x "$PHP" ]] || fail 'Configured PHP runtime is missing'
  [[ "$(node -p 'process.versions.node.split(".")[0]')" == 22 ]] || fail 'Node 22 required (at least 22.12 for Vite 8)'
  node -e 'if (Number(process.versions.node.split(".")[1]) < 12) process.exit(1)' || fail 'Node 22.12 or newer required'
  [[ -f "$DEPLOY_APP_DIR/.env" ]] || fail 'Production .env missing; run initial or restore it'

  ensure_remote_git_consistency
  mkdir -p storage/app
  PREVIOUS_SHA="$(git rev-parse HEAD)"
  if [[ "$REMOTE_NEEDS_PULL" == true || ! -f storage/app/deploy-previous-sha ]]; then
    printf '%s\n' "$PREVIOUS_SHA" > storage/app/deploy-previous-sha
  fi
  local maintained=false
  if [[ -f vendor/autoload.php ]]; then
    log 'Enabling maintenance mode for in-place update'
    "$PHP" artisan down --retry=60
    maintained=true
  fi
  if [[ "$REMOTE_NEEDS_PULL" == true ]]; then
    log 'Running git pull --ff-only origin main'
    git pull --ff-only origin main
  fi
  [[ "$(git rev-parse HEAD)" == "$DEPLOY_TARGET_SHA" ]] || fail 'Unexpected server HEAD after pull'
  mkdir -p storage/framework/{cache,sessions,views} storage/logs bootstrap/cache
  set_permissions
  log 'Installing PHP dependencies'
  "$PHP" "$composer_binary" install --no-dev --prefer-dist --no-interaction --optimize-autoloader
  "$PHP" "$composer_binary" check-platform-reqs --no-dev
  if [[ -f package.json ]]; then
    [[ -f package-lock.json ]] || fail 'package-lock.json required for reproducible frontend builds'
    log 'Installing Node dependencies and building frontend'
    npm ci --no-audit --no-fund
    npm run build
  fi
  # Only set APP_KEY when it is empty (first provisioning). Never rotate it on updates.
  if ! grep -Eq '^APP_KEY=base64:[A-Za-z0-9+/=]+' .env; then
    if grep -qE '^APP_KEY=[^[:space:]]+' .env; then
      log 'APP_KEY nonstandard but nonempty; preserving it'
    else
      log 'Generating initial Laravel APP_KEY'
      "$PHP" artisan key:generate --force
    fi
  fi
  log 'Checking integration config without network requests'
  "$PHP" artisan config:clear
  "$PHP" artisan app:integrations:check
  log 'Running production migrations'
  "$PHP" artisan migrate --force
  log 'Preparing and checking storage without replacing existing uploads'
  "$PHP" artisan inventory:storage-check --repair
  if [[ "$DEPLOY_RUN_SEED" == true ]]; then
    log 'Running allowlisted production seeds'
    "$PHP" artisan inventory:seed-production --force
    log 'Verifying seeded inventory images'
    "$PHP" artisan inventory:storage-check
  fi
  set_permissions
  log 'Optimizing application'
  "$PHP" artisan optimize:clear
  "$PHP" artisan optimize
  "$PHP" artisan app:integrations:check
  configure_nginx
  root systemctl reload "$PHP_FPM"
  if [[ "$DEPLOY_QUEUE_WORKER" == true ]] && root systemctl is-active --quiet "${SITE_ID}-queue.service"; then
    "$PHP" artisan queue:restart
    root systemctl restart "${SITE_ID}-queue.service"
  fi
  if [[ "$maintained" == true ]]; then
    "$PHP" artisan up
  fi
  log 'Deployed successfully'
}

main() {
  preflight
  trap 'printf "REMOTE ERROR: deployment failed; inspect maintenance mode and storage/app/deploy-previous-sha before recovery. No automatic database rollback was attempted.\n" >&2' ERR
if [[ "$DEPLOY_MODE" == initial ]]; then
  bootstrap
  clone_if_missing
  configure_database_and_env
  set_permissions
  configure_nginx
  release
  configure_background_services
  configure_tls
else
  release
fi
# Validate framework health and the dynamic homepage against the actual local vhost.
for health_path in /up /; do
  if [[ "$DEPLOY_ENABLE_TLS" == true ]]; then
    curl --fail --silent --show-error --max-time 20 --output /dev/null \
      --resolve "${DEPLOY_DOMAIN}:443:127.0.0.1" "https://${DEPLOY_DOMAIN}${health_path}" \
      || { "$PHP" artisan down --retry=60 || true; fail 'HTTPS health check failed; maintenance requested. Inspect nginx, PHP-FPM and Laravel logs.'; }
  else
    curl --fail --silent --show-error --max-time 20 --output /dev/null \
      --header "Host: ${DEPLOY_DOMAIN}" "http://127.0.0.1${health_path}" \
      || { "$PHP" artisan down --retry=60 || true; fail 'HTTP health check failed; maintenance requested. Inspect nginx, PHP-FPM and Laravel logs.'; }
  fi
done
log "Done: ${DEPLOY_DOMAIN} @ ${DEPLOY_TARGET_SHA}"

}

if [[ "${BASH_SOURCE[0]:-}" == "$0" || -z "${BASH_SOURCE[0]:-}" ]]; then
  main "$@"
fi
