# AutoPTPipeline

LLM-Augmented Web Penetration Testing Pipeline.

## Overview
This project is a modular Python framework for automated web security auditing. It separates vulnerability discovery from exploitation and uses an LLM for reasoning.

## Installation
1. Create a virtual environment:
```bash
uv venv
```

2. Activate the virtual environment:
```bash
source .venv/bin/activate
```

3. Install dependencies from pyproject.toml:
```bash
uv pip install .
```

4. Install Playwright browsers:
```bash
playwright install
```

## Usage
```bash
python3 -m scripts.main <TARGET_URL>
```
