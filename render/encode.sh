# encode.sh "0_p 3_p …": frames -> web film + still
cd "$(dirname "$0")/frames"; OUT="$(cd ../../assets/films && pwd)"
X="-an -c:v libx264 -profile:v high -preset slow -pix_fmt yuv420p -movflags +faststart -colorspace bt709 -color_primaries bt709 -color_trc bt709"
for n in $1; do i=${n%_*}; v=${n#*_}
 case $i in
 0|6|1) # rendered one way; in-between frames are filled in, then it plays there and back
  ffmpeg -v error -y -framerate 6 -i $n/%04d.jpg -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,split[a][b];[b]reverse,trim=start_frame=1[c];[a][c]concat,scale=out_color_matrix=bt709:out_range=tv" -crf 24 $X $OUT/$i-$v.mp4
  python3 -c "from PIL import Image;Image.open('$n/0000.jpg').save('$OUT/$i-$v.webp',quality=82,method=6)";;
 *) ffmpeg -v error -y -stream_loop 2 -framerate 24 -i $n/%04d.jpg -vf "scale=out_color_matrix=bt709:out_range=tv" -crf 23 $X $OUT/$i-$v.mp4
  python3 -c "from PIL import Image;Image.open('$n/0000.jpg').save('$OUT/$i-$v.webp',quality=82,method=6)";;
 esac; ls -la $OUT/$i-$v.*; done
