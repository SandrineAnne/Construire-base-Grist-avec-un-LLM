// SPDX-License-Identifier: EUPL-1.2
// Simule un navigateur ancien (type Edge/Chrome 109 et plus ancien) : retire les fonctions récentes avant le chargement de la page.
delete globalThis.Iterator; delete Promise.withResolvers; delete Array.prototype.toSorted; delete Array.prototype.toReversed; delete Array.prototype.with; delete Array.prototype.toSpliced;
delete Object.getPrototypeOf(Int8Array.prototype).toSorted; delete Array.prototype.findLast; delete Promise.try; delete Object.groupBy; delete Map.groupBy; delete URL.parse; delete URL.canParse;
delete Array.fromAsync; delete Set.prototype.union; delete Set.prototype.difference; delete Set.prototype.intersection; delete Math.sumPrecise; delete Uint8Array.prototype.toHex; delete Uint8Array.fromBase64; delete Error.isError; delete RegExp.escape;
