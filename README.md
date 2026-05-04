
judson@pi5:~/projects/yolo_people $ source 
myYOLO311/bin/activate


projects/
└── yolo_people/
    ├── main.py
    ├── detector.py
    ├── tracker.py
    ├── config.py
    ├── requirements.txt
    ├── README.md
    └── .gitignore
# projects/
# https://chatgpt.com/c/6956ba8e-606c-832f-ad42-4766e5a1e4b1


How to Restart YOLO projects

(FYI obsidian  inb ssh file has great info on ssh ito this pi5! )
judson@pi5:~/projects/yolo_people $  source /home/judson/projects/yolo_people/myYOLO311/bin/activate
(myYOLO311) judson@pi5:~/projects/yolo_people $ python --version 
which python
Python 3.11.6
/home/judson/projects/yolo_people/myYOLO311/bin/python
(myYOLO311) judson@pi5:~/projects/yolo_people $ 

Your venv is active and correct:

```bash
Python 3.11.6
/home/judson/projects/yolo_people/myYOLO311/bin/python
```

So you are in good shape.

## 1. Clean up your `requirements.txt`

Your current file has duplicate/conflicting entries:

```txt
ultralytics ==8.3.246
numpy == 1.26.4
opencv-python == 4.11.0.86
# opencv == 4.10.0

cython==3.2.4
lap == 0.5.13

opencv-python>=4.7.0
numpy>=1.25.0
torch>=2.1.0 +cpu
torchvision   ==   0.25+cpu
```

Use this instead:

```txt
ultralytics==8.3.246
numpy==1.26.4
opencv-python==4.11.0.86
matplotlib==3.10.8
cython==3.2.4
lap==0.5.13
```

Do **not** include this:

```txt
opencv-python>=4.7.0
numpy>=1.25.0
torch>=2.1.0 +cpu
torchvision==0.25+cpu
```

Reason: `ultralytics` will pull the Torch-related dependencies it needs, and `torch>=2.1.0 +cpu` is not valid requirements syntax.

If you want to document your actual Torch versions, make a comment instead:

```txt
# torch and torchvision are installed separately from the PyTorch CPU wheel index if needed.
```

---

## 2. Existing project: reopening `yolo_people`

Use this when you come back to this same project.

```bash
cd ~/projects/yolo_people
source myYOLO311/bin/activate
python --version
which python
```

Expected:

```bash
Python 3.11.6
/home/judson/projects/yolo_people/myYOLO311/bin/python
```

Then run:

```bash
python main.py
```

Do **not** run:

```bash
/usr/bin/python main.py
```

That bypasses your venv and causes missing-module errors.

---

## 3. Existing project: reinstall missing packages

Only do this if something is missing or you rebuilt the venv:

```bash
cd ~/projects/yolo_people
source myYOLO311/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

Then verify:

```bash
python -c "from ultralytics import YOLO; print('YOLO OK')"
python -c "import cv2; print(cv2.__version__)"
python -c "import numpy; print(numpy.__version__)"
```
