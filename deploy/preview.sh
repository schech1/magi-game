#!/bin/sh
set -eu
mkdir -p /opt/nebelpfad-snes
cd /opt/nebelpfad-snes
release=$(date +v%Y%m%d%H%M%S)
mkdir "$release"
tar -xzf /tmp/nebelpfad-snes-release.tgz -C "$release"
cd "$release"
python3 -B -m unittest -q
chmod -R a+rX .
install -m 644 deploy/nebelpfad-snes.service /etc/systemd/system/nebelpfad-snes.service
cd ..
ln -sfn "$release" current
systemctl daemon-reload
systemctl enable nebelpfad-snes.service
systemctl restart nebelpfad-snes.service
systemctl is-active nebelpfad-snes.service
