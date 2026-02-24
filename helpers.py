def format_name(first, last):
    return f"{first} {last}"

def parse_date(date_string):
    parts = date_string.split('-')
    return {'year': parts[0], 'month': parts[1], 'day': parts[2]}

class DataProcessor:
    def process(self, data):
        cleaned = [x.strip() for x in data]
        return cleaned
