set -e
curl -fsS http://172.17.0.1:8787/muse-bin -o /usr/local/bin/muse
echo "6fda12a6a4f236528dafa707384cf6395fe859b1438ef77c7be26ed9d7976839  /usr/local/bin/muse" | sha256sum -c -
chmod 755 /usr/local/bin/muse
mkdir -p "$HOME/.config/muse"
printf '%s' '{"schema_version": 1, "endpoint_transport": {"base_url": "http://172.17.0.1:8787", "auth": "bearer"}}' > "$HOME/.config/muse/settings.json"
