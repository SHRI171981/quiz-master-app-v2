import { reactive } from 'vue';

// Small shared toast store, used instead of blocking browser alerts.
export const toasts = reactive([]);

let nextId = 1;

export function toast(message, type = 'success', ms = 3000) {
  const id = nextId++;
  toasts.push({ id, message: String(message), type });
  setTimeout(() => {
    const i = toasts.findIndex((t) => t.id === id);
    if (i !== -1) toasts.splice(i, 1);
  }, ms);
}
