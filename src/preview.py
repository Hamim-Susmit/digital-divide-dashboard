"""Generate the README figure from ranked rows, without external chart packages."""
from html import escape


def preview(rows, median):
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 342" role="img">',
        '<title>Households with broadband in the three highest and lowest states</title>',
        '<rect width="800" height="342" rx="16" fill="#102f40"/>',
        '<g font-family="Arial, sans-serif" fill="white">',
        '<text x="28" y="40" font-size="23" font-weight="bold">Households with broadband</text>',
        '<text x="28" y="67" fill="#bed7df">Three highest and lowest states by share</text>',
        f'<text x="770" y="39" text-anchor="end" fill="#92e7d8">State median  {median:.2f}%</text>',
    ]
    for i, (state, value, _, gap) in enumerate(rows[:3] + rows[-3:]):
        y = 98 + 34 * i + (14 if i >= 3 else 0)
        end = 470 + gap * 34
        color = '#70dac8' if gap >= 0 else '#ffba84'
        lines.extend([
            f'<text x="28" y="{y+5}">{escape(state)}</text>',
            f'<line x1="470" y1="{y}" x2="{end}" y2="{y}" stroke="{color}" stroke-width="10"/>',
            f'<text x="680" y="{y+5}" text-anchor="end" fill="{color}">{gap:+.2f} pp</text>',
            f'<text x="770" y="{y+5}" text-anchor="end">{value:.2f}%</text>',
        ])
    lines.extend([
        '<path d="M470 82V298" stroke="#dbe9ec"/>',
        '<text x="28" y="324" font-size="14" fill="#bed7df">Bars show percentage points from the median. Source year unverified.</text>',
        '</g></svg>',
    ])
    return '\n'.join(lines) + '\n'
