import os
import tempfile
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from analyzer.cli import run_analysis
from analyzer.reporting.formatter import HTMLFormatter

app = FastAPI(
    title="Agent Analyzer Web App",
    description="Web interface for the Agent Analyzer SDK",
    version="0.1.0"
)

@app.get("/")
def read_root():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Agent Analyzer</title>
            <script src="https://cdn.tailwindcss.com"></script>
            <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
            <style>
                body { font-family: 'Inter', sans-serif; background-color: #000000; color: #ffffff; }
                .sleek-panel { border: 1px solid #333333; background-color: #0a0a0a; border-radius: 8px; }
                .btn { background-color: #ffffff; color: #000000; transition: all 0.2s; border: 1px solid #ffffff; }
                .btn:hover { background-color: #000000; color: #ffffff; }
                input[type="file"]::file-selector-button {
                    background-color: #ffffff;
                    color: #000000;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 4px;
                    margin-right: 16px;
                    cursor: pointer;
                    transition: all 0.2s;
                    font-weight: 500;
                }
                input[type="file"]::file-selector-button:hover {
                    background-color: #e5e5e5;
                }
            </style>
        </head>
        <body class="min-h-screen flex items-center justify-center p-8">
            <div class="sleek-panel p-10 max-w-2xl w-full shadow-2xl">
                <div class="mb-10 text-center">
                    <h1 class="text-3xl font-light tracking-tight mb-3">Agent<span class="font-bold">Analyzer</span></h1>
                    <p class="text-sm text-gray-400 font-light">Security • Profiling • Spec Validation</p>
                </div>
                
                <form action="/analyze" method="post" enctype="multipart/form-data" class="space-y-6">
                    <div>
                        <label class="block text-sm font-medium mb-2 text-gray-300">Agent Code (.py or .zip folder)</label>
                        <input type="file" name="file" accept=".py,.zip" class="w-full text-gray-300" required>
                    </div>
                    <div>
                        <label class="block text-sm font-medium mb-2 text-gray-300">Target Flow / Entry Point (Optional)</label>
                        <input type="text" name="entry_point" placeholder="e.g. main.py" class="w-full p-3 bg-black border border-gray-700 rounded-md text-white focus:outline-none focus:border-white">
                        <p class="text-xs text-gray-500 mt-1">Limits the Mental Map graph strictly to this file's flow.</p>
                    </div>
                    <div>
                        <label class="block text-sm font-medium mb-2 text-gray-300">Response Format</label>
                        <select name="format" class="w-full p-3 bg-black border border-gray-700 rounded-md text-white focus:outline-none focus:border-white">
                            <option value="html">Interactive HTML Report</option>
                            <option value="json">Raw JSON</option>
                        </select>
                    </div>
                    <button type="submit" class="w-full btn font-medium py-3 px-4 rounded-md mt-4">
                        Analyze Agent
                    </button>
                </form>
            </div>
        </body>
    </html>
    """)

@app.post("/analyze")
async def analyze_agent(file: UploadFile = File(...), format: str = Form("html"), entry_point: str = Form(None)):
    if not file.filename.endswith('.py') and not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="Only Python (.py) or ZIP (.zip) files are supported.")
        
    tmp_path = None
    tmp_dir = None
    try:
        if file.filename.endswith('.py'):
            # Handle single python file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".py") as tmp:
                content = await file.read()
                tmp.write(content)
                tmp_path = tmp.name
            target_path = tmp_path
        else:
            # Handle ZIP project folder
            tmp_dir = tempfile.mkdtemp()
            zip_path = os.path.join(tmp_dir, "uploaded.zip")
            with open(zip_path, "wb") as f:
                content = await file.read()
                f.write(content)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(tmp_dir)
            target_path = tmp_dir
            
        # Run analysis (without profiling in web mode for safety, unless sandboxed)
        # Entry point targets the Object Graph analyzer scope
        report = run_analysis(target_path, run_profile=False, entry_point=entry_point)
        report.target_name = file.filename # Restore original name for report
        
        # Cleanup
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
        if tmp_dir and os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir)
        
        if format == "json":
            return JSONResponse(content=report.model_dump())
        else:
            return HTMLResponse(content=HTMLFormatter.format(report))
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
