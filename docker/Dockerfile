# syntax=docker/dockerfile:1
# Serveur dedie Dirt Town pour Pterodactyl, d'apres deploy/docker/Dockerfile de
# https://github.com/EvanTrow/dirt-town-server (GPL-3.0). Aucun fichier du jeu dans l'image.
# Contexte : la racine du depot, avec src/ (sources modifiees) et docker/dist/ (DLL compilees).
FROM debian:trixie-slim

ARG WINE_BRANCH=stable
ARG VKD3D_PROTON_VERSION=3.2
ARG DXVK_VERSION=3.2
ARG SOURCE_URL=https://github.com/EvanTrow/dirt-town-server
LABEL org.opencontainers.image.source=$SOURCE_URL \
      org.opencontainers.image.licenses=GPL-3.0-only

ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8

# Wine 64 bits seulement : depuis Docker 29.4, le filtre seccomp par defaut refuse les connexions
# des programmes Linux 32 bits ("wine: socket : Function not implemented"), et le jeu est en 64 bits.
# Le paquet wine-stable exige la partie 32 bits, on en extrait donc juste les programmes.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl gnupg xvfb xauth zstd tini procps python3 tzdata \
      libvulkan1 mesa-vulkan-drivers vulkan-tools \
 && mkdir -pm755 /etc/apt/keyrings \
 && curl -fsSL https://dl.winehq.org/wine-builds/winehq.key | gpg --dearmor -o /etc/apt/keyrings/winehq-archive.key \
 && curl -fsSL -o /etc/apt/sources.list.d/winehq-trixie.sources \
      https://dl.winehq.org/wine-builds/debian/dists/trixie/winehq-trixie.sources \
 && apt-get update \
 && apt-get install -y --no-install-recommends wine-${WINE_BRANCH}-amd64 \
 && mkdir /tmp/wine && cd /tmp/wine \
 && apt-get download wine-${WINE_BRANCH} \
 && dpkg-deb -x wine-${WINE_BRANCH}_*.deb x \
 && cp -a x/opt/. /opt/ \
 && cd / && rm -rf /tmp/wine \
 && for b in wine wineserver wineboot; do ln -s /opt/wine-${WINE_BRANCH}/bin/$b /usr/local/bin/$b; done \
 && test ! -e /opt/wine-${WINE_BRANCH}/lib/wine/i386-unix \
 && rm -rf /var/lib/apt/lists/*

RUN useradd -m -d /home/container -u 1000 -s /bin/bash container \
 && mkdir -p /opt/dirt-town /opt/dtserver/dist \
 && chown container:container /opt/dirt-town

# Le modele du prefixe Wine : vkd3d-proton et le dxgi de DXVK (le runtime VC++ 64 bits est avec
# les DLL du serveur, dans dist/, copiees a cote du jeu). Il est copie dans
# /home/container au premier demarrage (demarrer.sh).
USER container
ENV WINEARCH=win64 WINEDEBUG=-all USER=container
RUN export WINEPREFIX=/opt/dirt-town/prefix \
 && xvfb-run -a sh -c 'WINEDLLOVERRIDES="mscoree,mshtml=" wineboot --init && wineserver -w' \
 && test -f "$WINEPREFIX/drive_c/windows/system32/kernel32.dll" \
 && curl -fsSL "https://github.com/HansKristian-Work/vkd3d-proton/releases/download/v${VKD3D_PROTON_VERSION}/vkd3d-proton-${VKD3D_PROTON_VERSION}.tar.zst" \
      | tar --zstd -x -C /tmp \
 && cp /tmp/vkd3d-proton-${VKD3D_PROTON_VERSION}/x64/d3d12.dll \
       /tmp/vkd3d-proton-${VKD3D_PROTON_VERSION}/x64/d3d12core.dll \
       "$WINEPREFIX/drive_c/windows/system32/" \
 && curl -fsSL "https://github.com/doitsujin/dxvk/releases/download/v${DXVK_VERSION}/dxvk-${DXVK_VERSION}.tar.gz" \
      | tar -xz -C /tmp \
 && cp /tmp/dxvk-${DXVK_VERSION}/x64/dxgi.dll "$WINEPREFIX/drive_c/windows/system32/" \
 && date -u +%Y%m%d%H%M%S > /opt/dirt-town/prefix.version \
 && chmod -R a+rX /opt/dirt-town \
 && rm -rf /tmp/vkd3d-proton-* /tmp/dxvk-* /home/container/.cache

USER root
COPY src/deploy/linux/run.sh src/deploy/linux/dtctl src/deploy/docker/entrypoint.sh /opt/dtserver/
COPY src/deploy/manager/ /opt/dtserver/manager/
COPY src/deploy/dtserver.toml.example src/LICENSE /opt/dtserver/
COPY docker/dist/ /opt/dtserver/dist/
COPY docker/demarrer.sh docker/reglages.py /opt/dirt-town/
RUN sed -i 's/\r$//' /opt/dtserver/*.sh /opt/dtserver/dtctl /opt/dirt-town/demarrer.sh /opt/dirt-town/reglages.py \
 && chmod 755 /opt/dtserver/*.sh /opt/dtserver/dtctl /opt/dirt-town/demarrer.sh \
 && chmod -R a+rX,go-w /opt/dtserver \
 && ln -s /opt/dtserver/dtctl /usr/local/bin/dtctl

# version=b : si le version.dll d'un mod (Mod Loader, dtclient) est copie avec le jeu, il est ignore.
ENV HOME=/home/container \
    PYTHONDONTWRITEBYTECODE=1 \
    DT_DIST_DIR=/opt/dtserver/dist \
    DT_SCREEN=1024x768x24 \
    DT_MAP=0 \
    LP_NUM_THREADS=8 \
    WINEDLLOVERRIDES="version=b;steam_api64=n;d3d12=n;d3d12core=n;dxgi=n;msvcp140,msvcp140_1,msvcp140_2,vcruntime140,vcruntime140_1,concrt140=n,b"

USER container
WORKDIR /home/container
STOPSIGNAL SIGINT
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["/opt/dirt-town/demarrer.sh"]
