// crop.ts in.png out.png x y w h scale  (coords in the input image's pixels)
import sharp from 'sharp';
const [i, o, x, y, w, h, s] = process.argv.slice(2);
await sharp(i).extract({ left: +x, top: +y, width: +w, height: +h }).resize(Math.round(+w * +s), Math.round(+h * +s), { kernel: 'nearest' }).png().toFile(o);
