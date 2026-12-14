# Dialog

A modal on `color-trench` (`radius-2xl`, `shadow-dialog`, up to 32rem wide) over a dimmed, blurred page.

## When to use

Confirm something that can't be undone ("Delete this study?"), or a short focused task (Approve a finding with a note). Not for messages that need no decision (use **Toast**).

## Markup

```html
<dialog class="dialog" aria-labelledby="end-title">
  <form method="dialog" class="p-6">
    <h2 id="end-title" class="text-lg font-semibold">Delete this study?</h2>
    <p class="mt-2 text-sm leading-relaxed text-ice/65">Its findings, approvals and audit trail go for everyone on the project. The survey files you brought in stay in the data hub.</p>
    <div class="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
      <button value="cancel" class="btn btn-secondary" autofocus>Keep study</button>
      <button value="end" class="btn btn-danger">Delete study</button>
    </div>
  </form>
</dialog>
```

## The consumer provides

Opening it with `showModal()`, a question as the title, the consequence in the body, and two buttons: the safe choice first in the code (it gets `autofocus`, and sits on the left on wide screens, at the bottom on phones), the action last. The native `<dialog>` works in every framework; a framework dialog (Radix, Headless UI, Angular CDK) is fine too.

## Backdrop

`color-abyss` at 72% with a 4px blur; light mode navy at 32%.
