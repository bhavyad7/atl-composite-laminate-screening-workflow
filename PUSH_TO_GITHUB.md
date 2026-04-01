# Push to GitHub Checklist

## 1. Open this folder in terminal

```powershell
cd "c:\Users\bhavy\OneDrive\Documents\Research Project\atl-composite-laminate-screening-workflow"
```

## 2. Initialize and commit

```powershell
git init
git add .
git commit -m "Initial curated ATL laminate research package"
```

## 3. Create a GitHub repo and connect remote

```powershell
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

## 4. Optional pre-push checks

```powershell
python --version
pip install -r requirements.txt
```

## 5. Optional cleanup before public release

- Remove `legacy/workbench_debug` if you only want final workflows.
- Verify presentation PDFs/PPTX are intended for public sharing.
- Confirm no confidential material remains in manuscript drafts.
