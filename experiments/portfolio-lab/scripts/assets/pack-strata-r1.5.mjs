import sharp from 'sharp';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';

const [source, output] = process.argv.slice(2);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const document = await io.read(source);
for (const texture of document.getRoot().listTextures()) {
  // Suppress isolated high-energy samples before mip filtering spreads them.
  const kernel = texture.getName().includes('Spall') ? 3 : 5;
  const bytes = await sharp(texture.getImage()).removeAlpha().median(kernel).blur(.7)
    .jpeg({ quality: 91, chromaSubsampling: '4:4:4' }).toBuffer();
  texture.setImage(bytes).setMimeType('image/jpeg');
}
await io.write(output, document);
