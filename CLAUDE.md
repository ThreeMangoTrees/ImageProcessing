# Repository Instructions

## Tasks and Commands Done by AI
After completing any user-requested task, append a new log entry to `z_static_data/tasks_and_commands_done_by_AI.txt`.

Rules:
- Append only. Never overwrite or delete existing content.
- Create the file if it does not already exist.
- Add one new entry per completed task session.
- Each entry must contain:
  1. Date-Time
  2. Tasks done
  3. Commands Ran
- Under "Tasks done", add brief bullet points describing the work completed.
- Under "Commands Ran", add each command as a bullet point followed by the reason it was run.

Use this exact format:

Date-Time
<current date-time>

Tasks done
- Task 1
- Task 2

Commands Ran
- Command 1 - Ran to do something 1
- Command 2 - Ran to do something 2

## Architecture changes in AI
- If any code change results in architecture change, update `architecture.md` file.