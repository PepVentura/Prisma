#!/usr/bin/env bash
# Prisma — paso 8: la voz (escuchar y hablar). Ver docs/20_voz.md.
# Instala faster-whisper (voz a texto), Piper (texto a voz) y openWakeWord («Ordenador»),
# descarga la voz en español y el modelo de Whisper, y prepara la copia del sonido para el ReSpeaker.
# Uso (en la Pi):  bash ~/prisma/software/instalacion/08_voz.sh
set -euo pipefail
CONF="$HOME/.config/prisma"
VOCES="$CONF/voces"
VOZ="es_ES-davefx-medium"
URL_VOZ="https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/davefx/medium"

echo "== 1/5 Paquetes del sistema =="
sudo apt-get install -y alsa-utils python3-numpy python3-scipy python3-requests python3-tqdm >/dev/null
echo "   arecord y aplay listos"

echo "== 2/5 Librerías de Python =="
pip install --user --break-system-packages -q faster-whisper piper-tts onnxruntime
pip install --user --break-system-packages -q --no-deps openwakeword==0.6.0
python3 - <<'EOF'
import openwakeword.utils as u
u.download_models(["embedding_model", "melspectrogram", "silero_vad"])
print("   openWakeWord listo")
EOF

echo "== 3/5 Voz de Piper ($VOZ) =="
mkdir -p "$VOCES"
for f in "$VOZ.onnx" "$VOZ.onnx.json"; do
    [ -s "$VOCES/$f" ] || curl -sfL -o "$VOCES/$f" "$URL_VOZ/$f"
done
echo "   $VOCES/$VOZ.onnx"

echo "== 4/5 Modelo de Whisper (base) =="
python3 -c "from faster_whisper import WhisperModel; WhisperModel('base', device='cpu', compute_type='int8'); print('   Descargado')"

echo "== 5/5 Sonido: copia para el ReSpeaker (cancelación de eco) =="
# El ReSpeaker solo puede quitar de lo que oye el sonido que recibe por su USB. Prisma suena por el DAC,
# así que se crea una salida «prisma» que manda lo mismo a los dos, y se pone como predeterminada.
if command -v pactl >/dev/null && pactl info >/dev/null 2>&1; then
    DAC=$(pactl list short sinks | awk '/hifiberry|snd_rpi/ {print $2; exit}')
    RES=$(pactl list short sinks | awk '/ReSpeaker|Lite|XMOS/ {print $2; exit}')
    if [ -n "$DAC" ] && [ -n "$RES" ]; then
        mkdir -p "$HOME/.config/pipewire/pipewire-pulse.conf.d"
        cat > "$HOME/.config/pipewire/pipewire-pulse.conf.d/prisma.conf" <<EOF
# Prisma: lo que suena va al DAC y, como referencia para el eco, al ReSpeaker
pulse.cmd = [
    { cmd = "load-module" args = "module-combine-sink sink_name=prisma slaves=$DAC,$RES" flags = [ ] }
    { cmd = "set-default-sink" args = "prisma" flags = [ ] }
]
EOF
        systemctl --user restart pipewire-pulse || true
        echo "   Salida «prisma» = $DAC + $RES"
    else
        echo "   No encuentro las dos salidas (DAC: '${DAC:-no}', ReSpeaker: '${RES:-no}')."
        echo "   Conecta el DAC (fase 4) y el ReSpeaker (fase 5) y vuelve a ejecutar este paso."
    fi
else
    echo "   Sin PipeWire en esta sesión: hazlo desde la sesión gráfica de la Pi (ver docs/20_voz.md)."
fi

systemctl --user restart prisma 2>/dev/null || true
echo
echo "Listo. Pulsa «Hablar» en la pantalla, o di «Ordenador» si ya tienes ~/.config/prisma/ordenador.onnx."
echo "Registro: journalctl --user -u prisma -f"
