def publish_batches(records):
    """Collect consecutive records into batches by destination."""
    groups = {}
    for destination, item in records:
        groups.setdefault(destination, []).append(item)
    return list(groups.items())
