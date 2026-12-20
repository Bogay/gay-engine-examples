# Provenance: Kuwahara

**How it was made:** written from the papers below. No shader code was read or copied.

- M. Kuwahara, K. Hachimura, S. Eiho, M. Kinoshita, "Processing of RI-angiocardiographic
  images", in *Digital Processing of Biomedical Images*, Plenum, 1976: the original filter
  (four square regions around the pixel; the one with the least variance gives the mean).
- G. Papari, N. Petkov, P. Campisi, "Artistic Edge and Corner Enhancing Smoothing", IEEE
  Transactions on Image Processing 16(10), 2007: the generalized filter this follows - a disc
  cut into N sectors, every sector's mean weighted by a power of its variance
  (`sharp` is that power's exponent q), instead of picking one region.
- Our own simplifications: each sector is read along 3 rays from the pixel (so every sector
  holds the pixel, and a sector across an edge is never a quiet one) with even weights
  instead of a Gaussian, and the variance is summed over r, g and b.
- Not done: the anisotropic version (J. E. Kyprianidis, H. Kang, J. Döllner, "Image and
  Video Abstraction by Anisotropic Kuwahara Filtering", Pacific Graphics 2009), which
  stretches the disc along the local edge direction.

Licence: the same as this repository.
