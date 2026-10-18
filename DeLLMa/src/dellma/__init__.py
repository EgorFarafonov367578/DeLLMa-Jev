"""DeLLMa: decision making under uncertainty with large language models.

Liu, Fu, Yogatama, Neiswanger. ICLR 2025. https://dellma.github.io
"""

import os

# The Bradley-Terry fits work on tiny matrices: multithreaded BLAS only adds contention
# (twice slower and ~20x the CPU time). Must be set before numpy is imported.
for _variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")
