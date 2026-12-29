import { CANDIDATES } from './core/portfolio-data.js';

const grid = document.querySelector('#candidate-grid');
for (const candidate of CANDIDATES) {
  const link = document.createElement('a');
  link.href = candidate.href;
  link.innerHTML = `<small>${candidate.code}</small><span>${candidate.name}</span>
    <small>${candidate.tags.join(' · ')}</small><span aria-hidden="true">↗</span>`;
  grid.append(link);
}
