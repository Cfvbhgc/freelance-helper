def format_duration(seconds: int) -> str:
    """Convert raw seconds into a human-readable string like '2h 15m 03s'."""
    if seconds < 0:
        seconds = 0

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    parts = []
    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    parts.append(f"{secs:02d}s")

    return " ".join(parts)
