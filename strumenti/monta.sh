#!/bin/bash
# Monta i fotogrammi in un ciclo muto che si richiude senza stacco. Uso: monta.sh fotogrammi uscita
set -euo pipefail
F="$1"; O="$2"; mkdir -p "$O"; D=0.6; ing=(); filtro=""; k=0; tot=0
nomi=($(ls "$F" | sed -n 's/^f\([0-9][0-9]\)_0000\.jpg$/\1/p' | sort)); nomi+=("${nomi[0]}")
for n in "${nomi[@]}"; do c=$(ls "$F" | grep -c "^f${n}_"); [ $k -eq $((${#nomi[@]}-1)) ] && c=20
  ing+=(-framerate 30 -t "$(awk "BEGIN{print $c/30}")" -i "$F/f${n}_%04d.jpg")
  filtro+="[$k:v]settb=1/30,fps=30,format=yuv444p[c$k];"
  if [ $k -eq 0 ]; then ult=c0; tot=$(awk "BEGIN{print $c/30}"); else off=$(awk "BEGIN{print $tot-$D}"); filtro+="[$ult][c$k]xfade=transition=fade:duration=$D:offset=$off[x$k];"; ult=x$k; tot=$(awk "BEGIN{print $tot+$c/30-$D}"); fi; k=$((k+1)); done
fine=$(awk "BEGIN{print $tot-20/30+$D}"); filtro+="[$ult]trim=$D:$fine,setpts=PTS-STARTPTS,hqdn3d=2:1.5:4:4,split[a][b];[a]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[g];[b]scale=1280:720:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p[p]"
COM=(-c:v libx264 -profile:v high -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart -an)
ffmpeg -hide_banner -loglevel warning -y "${ing[@]}" -filter_complex "$filtro" -map '[g]' "${COM[@]}" -preset slow -crf 26 -maxrate 3000k -bufsize 7M "$O/sfondo-1080.mp4" -map '[p]' "${COM[@]}" -preset slow -crf 27 -maxrate 1300k -bufsize 3M "$O/sfondo-720.mp4"
# immagini della pagina
q(){ ffmpeg -hide_banner -loglevel warning -y -i "$1" -vf "scale=$2:flags=lanczos${4:-}" -q:v 3 "$3"; }
[ -f "$F/foto_copertina.jpg" ] && { q "$F/foto_copertina.jpg" 1920:-2 "$O/copertina.jpg"; q "$F/foto_copertina.jpg" 1200:-2 "$O/anteprima.jpg" ",crop=1200:630"; }
