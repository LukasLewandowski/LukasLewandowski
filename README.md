<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/map-night.svg">
  <img src="assets/map-day.svg" width="100%" alt="Lukas Lewandowski, QA automation engineer in Switzerland. I test payments, build with Claude and make games. An inked medieval map where each of my projects is a place: a ship at sea, a post tower, a town gate, a besieged castle, a war camp and a wooden rally car on a forest road.">
</picture>
</p>

I've been testing software for more than ten years. Right now I automate end-to-end tests for payment systems at Wallee, mostly with Playwright, TypeScript and GitLab CI. After work I build my own apps and games with Claude Code.

## Claude picks the tests

<p><img src="assets/muster-roll.svg" width="100%" alt="An example: the diff changes refund.ts, Claude reads it and puts a wax seal on three of ten test shields: checkout, refund and webhook. Playwright runs the sealed ones."></p>

Running every end-to-end test on every merge request takes too long. So I built a CI job where an agent, made with the Claude Agent SDK, reads the diff and picks the specs worth running. Playwright then runs them as usual. If a change touches nothing the tests cover, the agent picks none.

I built it at work, so the code is private.

## Things I'm building

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://lukaslewandowski.github.io/agentholm/"><img src="assets/agentholm.jpg" width="100%" alt="Seven heroes around a campfire at dusk"></a>
      <h3>Agentholm <kbd>in progress</kbd></h3>
      <p>A dark-fantasy RPG for working with Claude Code. Send agents on quests in your own repositories, review their diffs and level up for finished work.</p>
      <p><a href="https://lukaslewandowski.github.io/agentholm/">Watch the video</a> or <a href="https://github.com/LukasLewandowski/agentholm">read the code</a></p>
    </td>
    <td width="50%" valign="top">
      <a href="https://cannon-castle-crusher.online"><img src="assets/cannon-castle-crusher.jpg" width="100%" alt="A brick castle collapsing at night under cannon fire"></a>
      <h3>Cannon Castle Crusher</h3>
      <p>A 3D physics game: knock the king and his guards off their castle with a cannon. It has 45 real castles, all generated in code with Three.js and Rapier.</p>
      <p><a href="https://cannon-castle-crusher.online">Play in the browser</a></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://devmail.space"><img src="assets/devmail.jpg" width="100%" alt="The DevMail inbox with test messages"></a>
      <h3>DevMail</h3>
      <p>Test inboxes for developers and QA. Catch the emails your app sends, read them in the browser or fetch them in a test through the API.</p>
      <p><a href="https://devmail.space">Open DevMail</a> or <a href="https://github.com/LukasLewandowski/devmail-plugins">get the Claude Code plugin</a></p>
    </td>
    <td width="50%" valign="top">
      <a href="https://travelmemory.world"><img src="assets/travel-memory.jpg" width="100%" alt="A dotted world map with pins for visited places and the wishlist"></a>
      <h3>Travel Memory <kbd>in progress</kbd></h3>
      <p>A map of everywhere you've been and everywhere you want to go, with a 3D globe. You can use it without an account.</p>
      <p><a href="https://travelmemory.world">Start your map</a></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <a href="https://polandia-rally.devqa.space"><img src="assets/polandia-rally.jpg" width="100%" alt="A blue and yellow rally car with the number 1 throws up water on a muddy forest road in autumn"></a>
      <h3>Polandia Rally</h3>
      <p>A rally in the browser, drawn with WebGPU: nine stages on tarmac, gravel, mud and snow, and four cars. It's my modified version of <a href="https://github.com/matthewthedude/rallybench">RallyBench</a> by Matthew Abides, who made the original game, its first stage and its first car. What I've changed so far:</p>
      <ul>
        <li><b>Stages and cars:</b> six new stages, the first one also dry and in winter, three more cars and a championship</li>
        <li><b>Driving:</b> more grip on tarmac, gravel and snow, and a handbrake that turns the car in a bend</li>
        <li><b>In the cabin:</b> a camera through the driver's eyes, and a co-driver who calls a hairpin only when it is one</li>
        <li><b>Sound:</b> exhaust backfires that crack like shots, and tyres on gravel and snow</li>
        <li><b>Best times:</b> a world table for every stage and car</li>
        <li><b>Look and language:</b> English and Polish, a new logo and typefaces, and Polish plates, crew names and stickers on the cars</li>
      </ul>
      <p><a href="https://polandia-rally.devqa.space">Play in the browser</a> or <a href="https://github.com/LukasLewandowski/polandia-rally">read the code</a></p>
    </td>
  </tr>
</table>

## What I work with

<table>
  <tr><td><b>Testing</b></td><td>Playwright, Cypress, TypeScript, Cucumber, Pact, WireMock, Postman, k6</td></tr>
  <tr><td><b>Pipelines</b></td><td>GitLab CI, GitHub Actions, Docker, Coolify, n8n</td></tr>
  <tr><td><b>AI</b></td><td>Claude Code, Claude Agent SDK, MCP, local LLMs</td></tr>
  <tr><td><b>Apps and games</b></td><td>SvelteKit, PostgreSQL, Three.js, Rapier</td></tr>
</table>

I also like fantasy books, PC games and medieval castles, which explains most of the above. My degree is in hydrogeology, which doesn't.

Find me on [X](https://x.com/lukaslewandev) and [LinkedIn](https://www.linkedin.com/in/lukasz-lewandowski-in/).
