# Workers in Herdr panes

How Foreman starts a worker, gives it its prompt, and learns that it stopped. Each worker is an interactive Claude Code session in a pane of its own, beside Foreman's pane, so that the owner can watch it work. The owner answers you, not the worker, except where a worker waits in a dialog, as "A worker's question" in `SKILL.md` says.

Never run `herdr update`, `herdr server stop`, or `herdr session stop`: each of them ends every pane's process, Foreman's own included. Close only panes that you opened.

## Your own pane

Read your pane's id from `herdr pane current`. Title it so that the owner can tell it from the workers:

```sh
herdr pane report-metadata <your pane id> --source valcraft-foreman --title "foreman · <project>"
```

`<project>` is the name of the repository's folder. A failed title does not stop you. At the end, clear it with `--clear-title` in place of `--title ...`.

## Read a worker

Read the worker's pane with `herdr pane read <pane id>`, if the pane is open.

## Start a worker

1. **Find a running worker first.** Run `herdr pane list`. A pane whose title starts with `propose · <change name>` or `apply · <change name>` is a worker of yours for that item, from earlier in this session. If its agent works, wait for it as "Wait" says, and start nothing. If it is settled, read its pane and handle it as "When the wait ends" says.
2. **Open a pane.** `herdr pane split --pane <your pane id> --direction right --cwd <checkout> --no-focus`, where `<checkout>` is your checkout. Read the new pane's id from `.result.pane.pane_id`.
3. **Title it** `<skill> · <change name> · claude`, with `--source valcraft-foreman`, as for your own pane.
4. **Start the agent.** The agent's name is `<skill>-<change name>`, such as `apply-ph-1-03`. If `herdr agent list` already holds that name, add `-2`, `-3`, and so on.

   ```sh
   herdr agent start <agent name> --kind claude --pane <pane id> -- --plugin-dir <plugin root>
   ```

   `--plugin-dir` makes the worker run the skills from the plugin root that `SKILL.md` names, ahead of any installed copy. When the command answers `agent_not_ready`, read the pane with `herdr pane read <pane id>`. A question of Claude Code itself, such as whether to trust the folder, is the owner's: tell the owner to answer it in that pane, and wait for the owner's word.
5. **Give it the prompt.** Write the prompt to a file in a folder that `mktemp -d` made, with the file tool, so that no shell changes its text. Then pass the file's content as one argument:

   ```sh
   herdr agent prompt <agent name> "$(cat <file>)"
   ```

   Do not add `--wait`: it can block long after the prompt arrived.

   Send the owner's answer to a worker's question the same way. When `herdr agent prompt` refuses it because the worker waits in a dialog, tell the owner to give the same answer in the pane titled `<skill> · <change name> · claude`.
6. **Confirm that it started.** `herdr agent get <agent name>` shows `working`, or the pane shows the worker at work on the prompt. If neither holds, read the pane, and tell the owner what it shows. Never send a prompt twice.

## Wait

Wait for a state other than the one the worker is in now. A wait whose state already holds returns at once.

```sh
herdr agent wait <agent name> --until idle --until done --until blocked --until unknown
```

- **In an interactive session,** run it as a background shell task with no timeout, then end your turn. Its exit wakes you, and the owner can talk to you while you wait.
- **In a session that ends with its turn,** such as `claude -p`, run it in the foreground with `--timeout`, in milliseconds below your shell's limit on one command. Run it again for as long as it times out.

## When the wait ends

Read the item's state again, as "Each step" in `SKILL.md` says. Then:

- **The worker's end is on origin:** `propose` pushed its branch with a "Review" section, or `apply` opened the final pull request or pushed a new line to `stop.md`. Close the worker's pane with `herdr pane close <pane id>`, and take the next step. A pushed branch of direct work without a pull request is not such an end, because `apply` also pushes it before its final run: handle it as the next case says.
- **Otherwise,** the worker's turn ended without its result. Herdr's `done` and `idle` mean that a turn ended, not that the work did. Read the pane with `herdr pane read <pane id>`:
  - The status line shows a background task of the worker's own, such as a shell or a monitor: it is still at work. Wait again with `--until working`, then with the states above.
  - A `propose` worker's last reply asks the owner a question in plain text: pass it on as "A worker's question" in `SKILL.md` says. When the pane does not show the start of the question, read further back with `--lines`.
  - The worker asks the owner something in a dialog, or the CLI asks for a permission (`blocked`): tell the owner that the worker in the pane titled `<skill> · <change name> · claude` waits there for an answer. Wait again with `--until working`, then with the states above.
  - Anything else: tell the owner what the pane shows, and wait for the owner's word.
- **`unknown`, or the agent is gone:** read the pane with `herdr pane get <pane id>`. A pane without its agent is a worker that ended: tell the owner, leave the pane open, and wait for the owner's word.

Never type into a worker's pane, and never press a key there. Its input box can hold a suggestion of the CLI's own, which a key would send.

## At the end

Close each pane that you opened and that is still open, with `herdr pane close <pane id>`. Clear your own pane's title.
