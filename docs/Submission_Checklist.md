# Peer review submission checklist

## What is prepared
- SQL schema and five mandatory stored procedure definitions, plus CheckBooking/GetOrderDetail.
- Python importer/client, interactive notebook and live test.
- Source workbook, normalized CSVs, reconciliation and actual-data previews.
- ER diagram PNG/PDF/SVG; editable Graphviz DOT.
- Tableau XML starter (.twb and .twbx), including two local CSV sources, five sheets and a dashboard specification.
- Offline tests (see tests/offline_results.txt).

## Complete on your computer
1. Run the MySQL SQL files, Python importer and live test. Save the output notebook.
2. Workbench: Database > Reverse Engineer > select the connection > select only little_lemon_capstone > execute > finish. Open or add an EER diagram and arrange the six tables. File > Save Model As > diagrams/Little_Lemon.mwb. Capture it with Snipping Tool.
3. Tableau: connect to MySQL, verify the starter or recreate the sheets, save tableau/Little_Lemon_Sales.twbx, and capture the real charts and dashboard.
4. Save the native PNG screenshots in evidence/ with the names in evidence/README.md.
5. Review the attached dataset and any screenshots for confidentiality and check whether course policy permits sharing the files. Create a GitHub repository named little-lemon-database via GitHub > New repository; choose Private unless peer-review sharing requires a permitted public repository. If private, grant only the access needed according to the course. Do not initialize the remote with README if pushing an existing local project.
6. From the extracted project folder:
```bash
git init
git branch -M main
git add .
git status
git commit -m "Complete Little Lemon database capstone"
git remote add origin https://github.com/YOUR-USERNAME/little-lemon-database.git
git push -u origin main
```
If the remote was already initialized, clone it first and copy the project files into the cloned folder rather than force-pushing. Sign into GitHub through the normal Git credential manager, not a password typed in a command. Check the repository's Files tab and open the SQL, diagram, notebook, and workbook files. Paste the real URL into the Coursera submission form.
7. Answer Yes to the checklist questions only after verifying the actual repository and each required stored procedure. No GitHub repo has been remotely created as part of this downloaded package.

Do not share actual database passwords, keys, tokens, personal exports or private screenshots. No fake screenshots are included.
