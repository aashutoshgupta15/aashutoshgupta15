// Draws the pictures of the README again: node commit-blocks/render.mjs
import { writeFile } from "node:fs/promises";
import { drawName } from "./name.mjs";
import { drawStack } from "./stack.mjs";

// The O lands last, because it is the odd one.
const name = { word: "AASHUTOSH", last: 6, title: "Aashutosh Gupta", line: "I design and build products." };

const save = (file, svg) => writeFile(new URL(file, import.meta.url), svg);
await save("name.svg", drawName({ ...name, width: 820, height: 310 }));
await save("name-small.svg", drawName({ ...name, width: 400, height: 280 }));
await save("stack.svg", drawStack(820));
await save("stack-small.svg", drawStack(400));
