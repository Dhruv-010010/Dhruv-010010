<p align="center">
  <img src="./assets/header.svg" width="100%" alt="Animated neural network: signals flow from inputs (python, math, data, papers, curiosity) through two hidden layers and light up the name Dhruv Gupta. Deep learning, transformers, mamba. A thinker and creator in how the world learns." />
</p>

<p align="center">
  <img src="https://komarev.com/ghpvc/?username=Dhruv-010010&label=forward%20passes&color=A78BFA&style=flat-square" alt="Profile views" />
</p>

<sub>📓 <code>dhruv.ipynb</code> · kernel: Python 3 (PyTorch) · status: always running</sub>

`In [1]:`

```python
import torch
from dhruv import DhruvGupta

model = DhruvGupta(pretrained="curiosity")
print(model)
```

`Out[1]:`

```text
DhruvGupta(
  (about): Embedding("a thinker and creator in how the world learns")
  (languages): Embedding(Python, C++, C, Java)
  (deep_learning): Sequential(
    (0): PyTorch()
    (1): TensorFlow()
    (2): Keras()
    (3): ScikitLearn()
    (4): OpenCV()
  )
  (data): Sequential(NumPy, pandas, Matplotlib, seaborn, Jupyter)
  (tools): Sequential(Anaconda, Streamlit, Git, Figma, Photoshop)
)
```

`In [2]:`

```python
from torchinfo import summary
summary(model)
```

`Out[2]:`

```text
===========================================================================
Layer (type:depth-idx)            Status       Focus
===========================================================================
DhruvGupta                        training     --
├─Project: 1-1                    building     a deep-learning project
├─MultiHeadAttention: 1-2         learning     Transformers
├─SelectiveSSM: 1-3               learning     Vision Mamba (Vim)
├─OpenSource: 1-4                 seeking      collaborators
└─ArchitectureSearch: 1-5         seeking      help designing new DL architectures
===========================================================================
Total params: ∞
Trainable params: ∞
Non-trainable params: 0
===========================================================================
```

`In [3]:`

```python
model.ask_me_about()
```

`Out[3]:`

```text
['Python', 'Machine Learning', 'Deep Learning']
```

`In [4]:`

```python
model.fun_fact()
```

`Out[4]:`

```text
'I can learn how things try to learn what they should learn'
```

`In [5]:`

```python
model.eval()
```

```pytb
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
RuntimeError: DhruvGupta() never stops training
```

`In [6]:`

```python
model.github.plot_stats()
```

`Out[6]:`

<p align="center">
  <img height="170" src="https://github-readme-stats.vercel.app/api?username=Dhruv-010010&show_icons=true&locale=en&border_radius=12&bg_color=0B0F1A&border_color=1E293B&title_color=FDE68A&text_color=CBD5E1&icon_color=FDBA74&ring_color=FDE68A" alt="Dhruv's GitHub stats" />
  <img height="170" src="https://github-readme-stats.vercel.app/api/top-langs?username=Dhruv-010010&layout=compact&locale=en&border_radius=12&bg_color=0B0F1A&border_color=1E293B&title_color=FDE68A&text_color=CBD5E1" alt="Dhruv's top languages" />
</p>

<p align="center">
  <img src="https://streak-stats.demolab.com/?user=Dhruv-010010&border_radius=12&background=0B0F1A&border=1E293B&stroke=334155&ring=FDE68A&fire=FDBA74&currStreakNum=E2E8F0&sideNums=E2E8F0&currStreakLabel=FDE68A&sideLabels=94A3B8&dates=64748B" alt="Dhruv's GitHub streak" />
</p>

`In [7]:`

```python
model.predict(x="let's collaborate")
```

`Out[7]:`

<p align="center">
  <a href="https://linkedin.com/in/dhruv-gupta-4042b0213"><img src="https://img.shields.io/badge/LinkedIn-connect-7DD3FC?style=for-the-badge&labelColor=0B0F1A&logo=data:image%2Fsvg%2Bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMjggMTI4Ij48cGF0aCBmaWxsPSIjZmZmIiBkPSJNMTE2IDNIMTJhOC45MSA4LjkxIDAgMDAtOSA4Ljh2MTA0LjQyYTguOTEgOC45MSAwIDAwOSA4Ljc4aDEwNGE4LjkzIDguOTMgMCAwMDktOC44MVYxMS43N0E4LjkzIDguOTMgMCAwMDExNiAzek0zOS4xNyAxMDdIMjEuMDZWNDguNzNoMTguMTF6bS05LTY2LjIxYTEwLjUgMTAuNSAwIDExMTAuNDktMTAuNSAxMC41IDEwLjUgMCAwMS0xMC41NCAxMC40OHpNMTA3IDEwN0g4OC44OVY3OC42NWMwLTYuNzUtLjEyLTE1LjQ0LTkuNDEtMTUuNDRzLTEwLjg3IDcuMzYtMTAuODcgMTVWMTA3SDUwLjUzVjQ4LjczaDE3LjM2djhoLjI0YzIuNDItNC41OCA4LjMyLTkuNDEgMTcuMTMtOS40MUMxMDMuNiA0Ny4yOCAxMDcgNTkuMzUgMTA3IDc1eiIvPjwvc3ZnPg%3D%3D" alt="LinkedIn" /></a>
  <a href="https://kaggle.com/dhruvgupta00101"><img src="https://img.shields.io/badge/Kaggle-notebooks-67E8F9?style=for-the-badge&labelColor=0B0F1A&logo=kaggle&logoColor=20BEFF" alt="Kaggle" /></a>
  <a href="https://leetcode.com/dhruv___01"><img src="https://img.shields.io/badge/LeetCode-solutions-FDBA74?style=for-the-badge&labelColor=0B0F1A&logo=leetcode&logoColor=FFA116" alt="LeetCode" /></a>
  <a href="mailto:dhruv.gupta.dev01@gmail.com"><img src="https://img.shields.io/badge/Email-say%20hi-F9A8D4?style=for-the-badge&labelColor=0B0F1A&logo=gmail&logoColor=EA4335" alt="Email" /></a>
  <a href="https://drive.google.com/drive/folders/1i1ZARTwZ_NJJlK6vAkEbq0hH8x-p8OEi?usp=drive_link"><img src="https://img.shields.io/badge/Experience-open%20folder-86EFAC?style=for-the-badge&labelColor=0B0F1A&logo=googledrive&logoColor=4285F4" alt="Experience" /></a>
</p>

<p align="center"><sub>📫 <a href="mailto:dhruv.gupta.dev01@gmail.com">dhruv.gupta.dev01@gmail.com</a></sub></p>
