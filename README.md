# quad-compressr

A quadtree-based image compression tool that recursively subdivides images based on color variance, creating a stylized compressed representation.

![Quadtree compression progression](examples/progression.gif)

## How It Works

1. Start with the entire image as a single region
2. Use a max-heap to track regions by variance (how "detailed" they are)
3. Repeatedly split the highest-variance region into 4 quadrants
4. Each region is represented by its average color
5. Stop after N iterations

Optimized using prefix sums for O(1) variance calculations.

## Installation

Requires Python 3.11+

```bash
# Clone the repo
git clone https://github.com/yourusername/quad-compressr.git
cd quad-compressr

# Install dependencies with uv
uv sync

# Or with pip
pip install pillow numpy
```

## Usage

```bash
# Basic usage
uv run python main.py input.jpg output.png

# Specify iteration count
uv run python main.py input.jpg output.png -n 5000

# Add colored outlines
uv run python main.py input.jpg output.png -n 1000 --outline 255,255,255

# Generate animated GIF showing progressive refinement
uv run python main.py input.jpg output.gif -n 2000 --gif

# GIF with custom frame settings
uv run python main.py input.jpg output.gif -n 2000 --gif --frame-interval 100 --frame-duration 50
```

### Options

| Option | Description |
|--------|-------------|
| `input` | Input image path (jpg, png, etc.) |
| `output` | Output image path |
| `-n, --iterations` | Number of splits to perform (default: 1000) |
| `--outline` | Cell outline color as R,G,B (e.g., `0,0,0` for black) |
| `--gif` | Output as animated GIF showing progressive refinement |
| `--frame-interval` | Capture a frame every N iterations (default: 50) |
| `--frame-duration` | Milliseconds per frame in GIF (default: 100) |

## Examples

### Without Outlines

| 100 iterations | 1000 iterations | 20000 iterations |
|----------------|-----------------|------------------|
| ![100](examples/100_iterations.png) | ![1000](examples/1000_iterations.png) | ![20000](examples/20000_iterations.png) |

### With Outlines

| 10 iterations | 100 iterations | 1000 iterations |
|---------------|----------------|-----------------|
| ![10 outline](examples/10_iterations_outline.png) | ![100 outline](examples/100_iterations_outline.png) | ![1000 outline](examples/1000_iterations_outline.png) |

## Project Structure

```
quad-compressr/
├── main.py          # CLI entry point
├── quadtree.py      # Core algorithm
├── pyproject.toml   # Project config
└── README.md
```
