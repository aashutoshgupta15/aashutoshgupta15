// Draws the pictures of the README. The workflow "Commit blocks" runs it every day.
//   GITHUB_TOKEN=... node commit-blocks/render.mjs <login>
//   node commit-blocks/render.mjs --days days.json     draws from a file: [{ date, count }]
import { readFile, writeFile } from "node:fs/promises";
import { drawGraph } from "./graph.mjs";
import { drawStack } from "./stack.mjs";

const fetchDays = async (login) => {
  const response = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: { authorization: `bearer ${process.env.GITHUB_TOKEN}`, "content-type": "application/json" },
    body: JSON.stringify({
      query: `query ($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
        weeks { contributionDays { date contributionCount } } } } } }`,
      variables: { login },
    }),
  });
  const { data, errors } = await response.json();
  if (!data?.user) throw new Error(`GitHub gave no calendar: ${JSON.stringify(errors ?? response.status)}`);
  return data.user.contributionsCollection.contributionCalendar.weeks.flatMap((week) =>
    week.contributionDays.map((day) => ({ date: day.date, count: day.contributionCount })),
  );
};

const [first, second] = process.argv.slice(2);
const days = first === "--days" ? JSON.parse(await readFile(second, "utf8")) : await fetchDays(first);
const save = (file, svg) => writeFile(new URL(file, import.meta.url), svg);
await save("graph.svg", drawGraph(days, { width: 820, height: 320 }));
await save("graph-small.svg", drawGraph(days, { width: 400, height: 290 }));
await save("stack.svg", drawStack(820));
await save("stack-small.svg", drawStack(400));
