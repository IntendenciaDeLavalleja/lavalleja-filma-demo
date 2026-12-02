const readyDrawers = new WeakSet<Element>();
const pendingSelections = new WeakMap<Element, HTMLButtonElement>();

export function retainFolderSelection(event: MouseEvent) {
  if (!(event.target instanceof Element)) return;
  const button = event.target.closest<HTMLButtonElement>("button.archive-folder");
  const drawer = button?.closest(".archive-drawer");
  if (!button || !drawer || readyDrawers.has(drawer)) return;

  // Remember a tap that arrived before React attached the folder's click handler.
  event.stopPropagation();
  pendingSelections.set(drawer, button);
}

export function activateFolderSelection(drawer: Element) {
  readyDrawers.add(drawer);
  const button = pendingSelections.get(drawer);
  pendingSelections.delete(drawer);
  if (button) queueMicrotask(() => {
    if (button.isConnected) button.click();
  });
}
