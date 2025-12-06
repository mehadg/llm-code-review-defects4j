# Chart Bug Localization Results

## Dataset
- Project: JFreeChart
- Bugs evaluated: 26 bugs (Chart_1 to Chart_26)
- Models: llama3, mistral:7b-instruct
- Total evaluations: 34 (some bugs skipped due to missing data)

## Accuracy Results

| Model | Bugs Evaluated | ±5 Lines | ±10 Lines | Avg Distance |
|-------|---------------|----------|-----------|--------------|
PS C:\Users\merie\OneDrive\Desktop\LOG 6306\extended project> git clone https://github.com/mehadg/llm-code-review-defects4j.git
Cloning into 'llm-code-review-defects4j'...
remote: Enumerating objects: 6, done.
remote: Counting objects: 100% (6/6), done.
remote: Compressing objects: 100% (3/3), done.
remote: Total 6 (delta 0), reused 0 (delta 0), pack-reused 0 (from 0)
Receiving objects: 100% (6/6), done.
PS C:\Users\merie\OneDrive\Desktop\LOG 6306\extended project> git status
warning: could not open directory 'Application Data/': Permission denied
warning: could not open directory 'Cookies/': Permission denied
warning: could not open directory 'Documents/My Music/': Permission denied
warning: could not open directory 'Documents/My Pictures/': Permission denied      
warning: could not open directory 'Documents/My Videos/': Permission denied        
warning: could not open directory 'Local Settings/': Permission denied
warning: could not open directory 'My Documents/': Permission denied
warning: could not open directory 'NetHood/': Permission denied
warning: could not open directory 'PrintHood/': Permission denied
warning: could not open directory 'Recent/': Permission denied
warning: could not open directory 'SendTo/': Permission denied
warning: could not open directory 'Start Menu/': Permission denied
warning: could not open directory 'Templates/': Permission denied
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
        ../../../../.bash_history
        ../../../../.cache/
        ../../../../.config/
        ../../../../.docker/
        ../../../../.gitconfig
        ../../../../.gradle/
        ../../../../.lesshst
        ../../../../.matplotlib/
        ../../../../.ollama/
        ../../../../.sonarlint/
        ../../../../.ssh/
        ../../../../.vscode/
        ../../../../.wakatime.cfg
        ../../../../.wakatime/
        ../../../../AppData/
        ../../../../Calibre Library/
        ../../../../Contacts/
        ../../../../Downloads/
        ../../../../Favorites/
        ../../../../LOG6306-Lab1/
        ../../../../LOG6306-Lab2/
        ../../../../LOG6306_replication_project_Evaluating_Large_Language_Models_for_Code_Review/
        ../../../../Links/
        ../../../../Music/
        ../../../../NTUSER.DAT
        ../../../../NTUSER.DAT{2ad838bc-efea-11ee-a54d-000d3a94eaa1}.TM.blf        
        ../../../../NTUSER.DAT{2ad838bc-efea-11ee-a54d-000d3a94eaa1}.TMContainer00000000000000000001.regtrans-ms
        ../../../../NTUSER.DAT{2ad838bc-efea-11ee-a54d-000d3a94eaa1}.TMContainer00000000000000000002.regtrans-ms
        ../../../
        ../../../../Saved Games/
        ../../../../Searches/
        ../../../../TP1/
        ../../../../TP3/
        ../../../../Videos/
        ../../../../WebGoat/
        ../../../../ZAP/
        ../../../../cloudgoat/
        ../../../../elasticsearch-9.1.3-windows-x86_64.zip
        ../../../../elasticsearch-9.1.3-windows-x86_64/
        ../../../../get-pip.py
        ../../../../log6307e-alpha-final_project/
        ../../../../ngrok-v3-stable-windows-amd64.zip
        ../../../../ngrok.exe
        ../../../../ntuser.dat.LOG1
        ../../../../ntuser.dat.LOG2
        ../../../../ntuser.ini
        ../../../../orchestron-community/
        ../../../../postgresql_18.exe
        ../../../../project-fixed/
        ../../../../projects/
        ../../../../scikit-learn/
        ../../../../sonarqube/

nothing added to commit but untracked files present (use "git add" to track)       
PS C:\Users\merie\OneDrive\Desktop\LOG 6306\extended project> | mistral:7b-instruct | 17/26 | 5.9% | 5.9% | 285 lines |

## Best Performers
- Chart_10: Both models identified line 65-66 (exact match)
- Chart_24: llama3 identified line 126 (exact match)
- Chart_22: llama3 within 3 lines of bug

## Worst Performers
- Chart_1: mistral off by 1600 lines
- Chart_12: Both models off by 400+ lines
- Chart_8: Both models off by 454 lines

## Conclusion
- llama3 outperforms mistral significantly
- Both models struggle with complex bugs
- Accuracy is low compared to traditional fault localization tools
