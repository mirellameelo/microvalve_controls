from app import create_app
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("-d", "--debug", help="Enable debug mode", action="store_true")
args = parser.parse_args()

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)