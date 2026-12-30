# Wtf went on in my head

## What are the jobs

### Analysing build failure
- Start: When build fails
- Work: Look at logs and files based on err
- End: When you find an issue or you timeout

#### Question: Special cases of file 
- Secrets: dont read
- files outside repo: ask user perm
- Very large files: chunk. you tell the LLM youre on x/MAX_LINES lines and youre gonna get more chunks later

### Review PRs and add comments/suggest changes
- Start: When PR is raised
- Work: Read files and understand the code, write comments, suggest changes, run suggested changes to verify
- End: All files are read and reviewed

### Make changes to files
- Start: When accept change or edit is used
- Work: open and read files, write to the file
- End: when all the files are edited and closed

## Memory

### How do I store it? 
- Brute force would be to store in a file or something which again has its own problems. 
- My instinct was to have a graph kinda memory since everything is connected or needs to have some kind of "past" that needs to be understood. 
- Some ways are: saved list, notes file, vector search, knowledge graph, self-managed memory
- Thinking of having a vector search and then graph in the bg
- 