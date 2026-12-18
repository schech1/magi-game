#!/bin/sh
set -eu
cd /opt/nebelpfad
release=$(date +v%Y%m%d%H%M%S)
mkdir "$release"
tar -xzf /tmp/nebelpfad-release.tgz -C "$release"
cd "$release"
python3 -B -m unittest -q
chmod -R a+rX .
install -m 644 deploy/nebelpfad.service /etc/systemd/system/nebelpfad.service
cd ..
ln -sfn "$release" current
systemctl daemon-reload
systemctl enable nebelpfad.service
systemctl restart nebelpfad.service
systemctl is-active nebelpfad.service
