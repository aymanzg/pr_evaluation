let seq = 0
/** Stable key for a row that may not have a server name yet. */
export const rowKey = (r) => r.name || r._k || (r._k = `new-${Date.now()}-${++seq}`)
