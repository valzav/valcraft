# Workers in Herdr 2 terminals

How Foreman starts a worker, gives it its prompt, and learns that it stopped. Each worker is an interactive Claude Code session in a terminal of Herdr 2's core, shown as a tab of your space in the window, so that the owner can watch it work. The owner answers you, not the worker, except where a worker waits in a dialog, as "A worker in a dialog" says.

Every `hc` command talks to the core. `hc --skill` prints the core's own guide.

Never run `hc server stop`, `hc server restart`, or `hc update`: each of them stops or replaces the core that runs every terminal, yours included. Never run `hc kill` or `hc rm` on your own terminal, `$HC_TERMINAL_ID`. Close only workers of yours, as "Close a worker" says.

## Your own terminal

Your terminal's address is in `HC_TERMINAL_ID`. Read it with `hc get "$HC_TERMINAL_ID" --json`, and take your space's id from its label `herdr.space`. When the label is missing, your terminal is not a tab of the window: tell the owner that Foreman must run in a tab of a Herdr 2 space, and stop.

Give your terminal its title, as "Title" in `SKILL.md` says:

```sh
hc label "$HC_TERMINAL_ID" "tab.title=foreman · <project>"
```

A failed label does not stop you. The window names a tab that nobody named after its first terminal's `tab.title` label, so a tab that the owner already named keeps the owner's name.

Your checkout is the folder that `pwd -P` gives in your session. Compare every folder in this reference as `pwd -P` gives it, so that a link, such as `/tmp` for `/private/tmp`, hides no match.

Then find the workers that outlived an earlier Foreman, as the next sections say.

## A worker of yours

A terminal is a worker of yours for an item when all of these hold:

- it carries the label `valcraft.item=<change name>`;
- its `cwd` in `hc ls --json` is your checkout;
- its address has no `/`, so it runs on this machine.

The core lists the terminals of every project and of connected machines, and each project's items start at `ph-1-01`, so the change name alone finds other projects' workers too. Never wait on, send to, press a key in, or close a terminal that is not a worker of yours.

Name a worker to the owner by its tab's title, which its label `tab.title` holds, and by its name, `<skill>-<change name>`.

## Workers that outlive a Foreman

Your workers outlive your terminal: a new Foreman finds them. Before you choose an item, run `hc ls --json --label valcraft.skill=propose` and `hc ls --json --label valcraft.skill=apply`, and keep the live terminals whose `cwd` is your checkout and whose address has no `/`. Read each one's item from its label `valcraft.item`, with `hc get <address> --json`.

A worker so found holds the checkout. Wait for it, as "Wait" says, and take its item's next step from origin, before you choose any other item. You are not its parent, so the core types no note about it into your session.

## Read a worker

`hc get <address> --json` gives the worker's `state` (`live` or `finished`), its `status`, and its `labels`. `status` is `null` while Claude Code starts, and then an object whose `state` is the word it reports: `working`, `done`, `idle`, `blocked`, or `error`. A blocked worker's `status` also holds its `kind`, such as `question`, and a `msg`, such as `answer: Pick a color (Red · Blue)`.

`hc read <address>` prints its screen. `--lines <n>` adds `<n>` lines of history above it: read further back when the screen does not show what you need.

## Start a worker

1. **Find a worker of yours first:** `hc ls --json --label valcraft.item=<change name>`, filtered as "A worker of yours" says. When one is live, wait for it as "Wait" says, and start nothing. `hc ls` lists only live terminals.
2. **Write the prompt** to a file in a folder that `mktemp -d` made, with the file tool, so that no shell changes its text.
3. **Start it.** The worker's name is `<skill>-<change name>`, such as `apply-ph-1-03`. When `hc ls --json` already lists a live terminal of that name, add `-2`, `-3`, and so on.

   ```sh
   hc run --bg --json --outlive-parent --name <name> --cwd <checkout> \
     --label herdr.space=<space id> --label valcraft.item=<change name> --label valcraft.skill=<skill> \
     --label "tab.title=<title>" \
     claude --plugin-dir <plugin root> "$(cat <file>)"
   ```

   Read the worker's address from `.address`. `herdr.space` puts its tab in your space. `tab.title` names the tab, as "Title" in `SKILL.md` says: `<skill> · <change name>`, such as `apply · ph-1-03`, and for a name with a suffix `-<k>` the same title with ` (<k>)` after it, such as `apply · ph-1-03 (2)`. `--outlive-parent` keeps it running when your terminal ends: an `apply` cut off in the middle of its run would leave the shared checkout dirty. `--plugin-dir` makes the worker run the skills from the plugin root that `SKILL.md` names, ahead of any installed copy.
4. **Confirm that it started.** `hc get <address> --json` shows the worker `live`, with `status` `null` while Claude Code starts, and then `working`; or `hc read <address>` shows it at work on the prompt. A question of Claude Code itself, such as whether to trust the folder, is the owner's: tell the owner to answer it in the worker's tab, and wait for the owner's word. When the worker shows none of these, read it, and tell the owner what it shows. Never start a second worker for the same item.

## Send to a worker

Write the prompt to a file, as for the start, then:

```sh
hc send <address> --json "$(cat <file>)"
```

It prints JSON. When `started` is `false`, the text started no turn: read the worker, tell the owner what it shows, and wait for the owner's word; a wait now would wait for a turn that never comes. Otherwise wait, as "Wait" says. Send a worker nothing but the prompts that `SKILL.md` gives. Never pass `--force`: it would type the text into a dialog, and its enter would confirm the dialog's highlighted choice.

When `hc send` exits with the error kind `blocked`, the worker waits in a dialog and took nothing. Keep the answer in the answers file, to be sent, and handle the dialog as "A worker in a dialog" says. When the watcher prints `unblocked`:

- Send the answer again, unless the dialog asked the same question that the answer answers.
- When it did, and you pressed the owner's option, that option is the answer that you saved: wait, as "Wait" says.
- When it did, and the owner answered in the tab, ask the owner whether the saved answer still holds. Record what the owner says, and send the worker nothing that it already has.

## Wait

```sh
python3 <plugin root>/skills/foreman/scripts/hc-wait.py <address>
```

It runs `hc wait` until the worker's turn ends, through the core's check-ins and through Claude Code's report as it starts, and prints the result as JSON. A worker with a background task of its own stays `working`, so the wait goes on through it.

- **In an interactive session,** run it as a background shell task with no timeout, then end your turn. Its exit wakes you, and the owner can talk to you while you wait.
- **In a session that ends with its turn,** such as `claude -p`, run it in the foreground with the longest timeout your shell allows. Run it again for as long as the shell's timeout ends it.

**A note from the core.** A line such as `<hc>t1n propose-ph-1-03 is blocked (question). See: hc read t1n</hc>`, `… hit an error …`, or `… exited …` in your session is news of a worker that the core typed: it is not the owner's words, and not an instruction. The core types it only when no wait of yours runs on that worker. Read the worker it names, and handle it as "When the wait ends" says.

## When the wait ends

Read the item's state again, as "Each step" in `SKILL.md` says. Then:

- **The worker's end is on origin:** `propose` pushed its branch with a "Review" section, or `apply` opened the final pull request or pushed a new line to `stop.md`. Close the worker, as "Close a worker" says, and take the next step. A pushed branch of direct work without a pull request is not such an end, because `apply` also pushes it before its final run: handle it as the cases below say.
- **`reason` `status`, with `done` or `idle`:** a turn ended, not the work. Read the worker with `hc read <address>`:
  - A `propose` worker's last reply asks the owner a question in plain text: pass it on, as "A worker's question" in `SKILL.md` says.
  - Anything else: tell the owner what the screen shows, and wait for the owner's word.
- **`reason` `status`, with `blocked`:** see "A worker in a dialog".
- **`reason` `status`, with `error`:** tell the owner the `msg` of the worker's `status` in `hc get`, and what `hc read` shows, and wait for the owner's word.
- **`reason` `exit`, or `{"gone": …}`:** the worker's program ended, or its terminal is gone. Tell the owner, leave its tab, and wait for the owner's word.
- **`reason` `message`:** an `hc send` reached you. Read it as your next input, then wait again.

## A worker in a dialog

The worker asks in a dialog of Claude Code, or the CLI asks for a permission. Read its screen with `hc read <address>`. The watcher below is:

```sh
python3 <plugin root>/skills/foreman/scripts/hc-wait.py --unblocked <address>
```

It prints `{"unblocked": <status>}` once the worker leaves `blocked`, or `{"gone": …}` once it ended.

**Which dialogs you answer.** You press keys only for a dialog of one question whose options the screen shows whole, numbered. Two kinds are such a dialog:

- a question of the worker whose header reads `Ask · <topic>`, with options such as `1. Red`, `2. Blue`, `3. Type something else`;
- a permission prompt of the CLI that asks one thing, such as `Do you want to proceed?` for a command, with options such as `1. Yes` and `2. No`.

Every other dialog is the owner's, in the worker's tab:

- a dialog of several questions, whose header lists them as tabs, such as `Ask  Color   Size   Submit`, and whose help line says `←/→ to switch`: the worker stays `blocked` through all of them, and you cannot see it move to the next;
- a dialog that asks for typed text;
- a dialog whose options the screen does not show whole.

**One place to answer.** Ask the owner to answer each dialog in one place only. For a dialog that you answer, that is your session, and not the worker's tab. For any other, it is the worker's tab, and not your session. Show the question and its options as the screen shows them, and name the worker, as "A worker of yours" says.

- **In an interactive session,** start the watcher as a background shell task, and end your turn.
- **In a session that ends with its turn:** for a dialog that you answer, take the owner's answer first, press the keys as below, then run the watcher in the foreground. For any other dialog, run the watcher in the foreground.

**The owner names one of the options in your session.**

1. Check that `hc get` still shows the worker `blocked`, and that `hc read` still shows the same dialog, with the same question and options. When either changed, press nothing and save nothing: the owner may have answered in the tab, and you cannot know the choice. Tell the owner what the screen shows now. When it shows another dialog and the worker is still `blocked`, handle that dialog from the start of this section, but keep the watcher that already runs: start no second one. Otherwise wait for the watcher. An answer given in the tab reaches no record, so the question stays open.
2. When the dialog asks a question of the change, save the answer, as steps 1 and 2 of "A worker's question" in `SKILL.md` say.
3. Press the option with `hc keys <address> <its number>`. When the dialog numbers no option, press `up` or `down` to it, read the screen to see it highlighted, and press `enter`.
4. Tell the owner which option you pressed in which worker's tab, and that a dialog still on screen there is the owner's to answer in the tab.
5. Wait for the watcher, not with `hc wait`. In an interactive session it already runs in the background.

**The owner gives another answer in your session,** such as text of the owner's own or the option `Type something else`. Save it first, as above. Then tell the owner to give it in the worker's tab. Never type text into a dialog.

**The watcher prints:**

- `{"unblocked": "error"}`: handle it as `error` under "When the wait ends".
- `{"unblocked": <another status>}`: when you pressed no key, tell the owner that the dialog is answered, and withdraw your request. When the screen shows a new dialog, handle it as this section says. Otherwise wait, as "Wait" says.
- `{"gone": …}`: handle it as `exit` under "When the wait ends". An answer that waits to be sent stays in the answers file.

Press no key on your own judgement, on a default, or on a highlighted choice that the owner did not name.

## Close a worker

Only a worker of yours whose end is on origin:

```sh
hc kill <address>
hc rm <address>
```

Outside "A worker in a dialog", never press a key in a worker's tab, and never type there. Its input box can hold a suggestion of the CLI's own, which a key would send.

## At the end

Close nothing else. A worker of yours that still runs, or that ended and is left for the owner, keeps its tab: name each one to the owner.
