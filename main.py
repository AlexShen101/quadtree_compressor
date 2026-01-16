import argparse
from quadtree import queue_loop, render, compress_to_gif


def parse_color(value: str) -> tuple[int, int, int]:
    """Parse color as 'R,G,B' string."""
    try:
        r, g, b = map(int, value.split(","))
        if not all(0 <= c <= 255 for c in (r, g, b)):
            raise ValueError
        return (r, g, b)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"Invalid color '{value}'. Use format: R,G,B (e.g., 0,0,0)"
        )


def main():
    parser = argparse.ArgumentParser(
        description="Quadtree image compression"
    )
    parser.add_argument("input", help="Input image path")
    parser.add_argument("output", help="Output image path")
    parser.add_argument(
        "-n", "--iterations",
        type=int,
        default=1000,
        help="Number of iterations (default: 1000)"
    )
    parser.add_argument(
        "--outline",
        type=parse_color,
        default=None,
        help="Outline color as R,G,B (e.g., 0,0,0 for black)"
    )
    parser.add_argument(
        "--gif",
        action="store_true",
        help="Output as animated GIF showing progressive refinement"
    )
    parser.add_argument(
        "--frame-interval",
        type=int,
        default=50,
        help="Capture a frame every N iterations (default: 50)"
    )
    parser.add_argument(
        "--frame-duration",
        type=int,
        default=100,
        help="Milliseconds per frame in GIF (default: 100)"
    )

    args = parser.parse_args()

    print(f"Compressing {args.input} with {args.iterations} iterations...")

    if args.gif:
        compress_to_gif(
            args.input,
            args.iterations,
            args.output,
            frame_interval=args.frame_interval,
            outline=args.outline,
            frame_duration=args.frame_duration,
        )
    else:
        root = queue_loop(args.input, args.iterations)
        result = render(root, root.width, root.height, outline=args.outline)
        result.save(args.output)

    print(f"Saved to {args.output}")


if __name__ == "__main__":
    main()
