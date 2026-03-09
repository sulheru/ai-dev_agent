#!/usr/bin/env bash

echo "====================================="
echo "AI-DEVELOPER BOOTSTRAP"
echo "====================================="

PROJECT_DIR="$HOME/fada/ai-developer"

echo ""
echo "Creating project directory..."

mkdir -p $PROJECT_DIR
cd $PROJECT_DIR

echo ""
echo "Installing system utilities..."

sudo apt update
sudo apt install -y 
sqlite3 
ripgrep 
tree

echo ""
echo "Creating project structure..."

mkdir -p src/ai_developer
mkdir -p src/ai_developer/api
mkdir -p src/ai_developer/domain
mkdir -p src/ai_developer/runtime
mkdir -p src/ai_developer/tools
mkdir -p src/ai_developer/persistence
mkdir -p src/ai_developer/common
mkdir -p tests
mkdir -p runs
mkdir -p logs
mkdir -p data

echo ""
echo "Creating base files..."

touch README.md
touch requirements.txt

echo ""
echo "Creating initial requirements..."

cat > requirements.txt << 'REQ'
fastapi
uvicorn
pydantic
sqlalchemy
aiosqlite
python-dotenv
rich
REQ

echo ""
echo "Installing python dependencies..."

pip install -r requirements.txt

echo ""
echo "Creating main entrypoint..."

cat > app.py << 'PY'
from fastapi import FastAPI

app = FastAPI(title="AI Developer Agent")

@app.get("/")
def root():
return {"status": "AI Developer running"}
PY

echo ""
echo "Bootstrap complete."
echo "Project directory:"
echo "$PROJECT_DIR"

echo ""
echo "Structure:"
tree -L 2
