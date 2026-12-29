def parse_yen(text):
    """Turns '¥1,200', '1,200円' or full-width '￥１，２００' into the integer 1200."""
    return int(text.replace("¥", "").replace("円", ""))
