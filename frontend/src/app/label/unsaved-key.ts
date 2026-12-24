/** Key of the unsaved choices of one item (FR-016, FR-078): task and position. */
export function unsavedKey(taskId: number, position: number): string {
  return `label-item:${taskId}:${position}`;
}
