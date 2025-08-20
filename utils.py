import re

# this function parses number text mixed size such as 20MB to bytes 
def parsesize(size_str):
    match = re.match(r'(\d+)([KMGTP]?[B])',size_str.strip(), re.IGNORECASE)
    if not match:
        raise ValueError(f"Invalid size format: {size_str}")
    else:
        size, unit = match.groups()
        size = int(size)
        unit = unit.upper()

        if unit == 'KB':
            return size * 1024;
        elif unit == 'MB':
            return size * 1024 ** 2
        elif unit == 'GB':
            return size * 1024 ** 3
        elif unit == 'TB':
            return size * 1024 ** 4
        elif unit == 'PB':
            return size * 1024 ** 5
        else:
            raise ValueError(f'unsupported unit: {size}')

