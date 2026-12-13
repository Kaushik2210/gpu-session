# GPU session

Instructions for running two small benchmarks on a PC with an NVIDIA GPU
(written for an RTX 5060 on Windows 10 or 11).

Thanks for lending your GPU. It should take **about an hour**, mostly waiting for
downloads. You need an internet connection and about 10 GB of free disk space.
Nothing needs administrator rights apart from the installers in step 1, and the
script only installs things inside its own folder.

## 1. Install three things (skip any you already have)

| What | Where | Note |
|---|---|---|
| Latest NVIDIA driver | NVIDIA app, or https://www.nvidia.com/drivers | restart afterwards |
| Python 3.12 | https://www.python.org/downloads/release/python-31210/ | tick **Add python.exe to PATH** |
| Git | https://git-scm.com/downloads | the default options are fine |

## 2. Check they work

Open **PowerShell** (press Start, type `powershell`) and run these one at a time:

```powershell
nvidia-smi
```

```powershell
python --version
```

```powershell
git --version
```

`nvidia-smi` should show your graphics card. Python should say 3.10, 3.11, 3.12
or 3.13.

## 3. Run it

Close games and anything else using the graphics card, and plug a laptop into
power. Then:

```powershell
cd $HOME
```

```powershell
git clone https://github.com/Kaushik2210/gpu-session.git
```

```powershell
cd gpu-session
```

```powershell
python run_all.py
```

It prints what it is doing and ends with a summary of five steps, each marked
`OK` or `FAILED`.

## 4. Send the results back

Send the file **`send-this-back.zip`** from the `gpu-session` folder
(`C:\Users\<your name>\gpu-session`).

Send it even if steps failed. The error messages are inside, and they are how we
fix it. The log contains folder paths, which include your Windows user name.

## 5. Clean up (optional)

Delete the `gpu-session` folder. That removes everything the script installed.
Python and Git stay until you uninstall them.

## If something goes wrong

| You see | Do this |
|---|---|
| `python` is not recognized, or the Microsoft Store opens | Reinstall Python with **Add python.exe to PATH** ticked, then open a new PowerShell |
| `git` is not recognized | Install Git, then open a new PowerShell |
| `no NVIDIA driver found` | Install the driver and restart the PC |
| `installing packages failed` | Check the internet connection and run `python run_all.py` again |
| A step says `FAILED` | Nothing to fix. Send the zip |

Running `python run_all.py` again is always safe.

---

Background on what is being measured and why: [CONTEXT.md](CONTEXT.md).
