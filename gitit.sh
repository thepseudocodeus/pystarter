
#!/bin/bash

echo "# pystarter" >> README.md
git init
git add .
git commit -m "first commit"
git branch -M main
git remote add origin git@github.com-aji:thepseudocodeus/pystarter.git
git push -u origin main