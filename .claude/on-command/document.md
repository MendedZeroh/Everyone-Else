# Showing an in-world document

Use this look for letters, notices, ledgers and maps, so every document in the story looks like it came from the same world. The sample is made for a world of ink, paper and sealing wax. "Other times", below, is for the rest.

## When

- A character views a readable prop, and seeing it adds something. Most replies need none.
- Respect the role lock on sealed items: a sealed document is shown only once someone opens it on the page. If it lies in a player character's hands, the user's message has to open it.
- The words on it follow the same rules as speech: what the writer knows, in their own voice, in the terms of their world.

## How

1. Load the app's visuals tool: `read_me` with the `art` module once per session, then `show_widget` with one SVG. Where that tool's own style advice differs (flat design, a sentence that announces the drawing), this look wins.
2. Start from the sample below and change only what the document needs: its words, first letter, seal, colors and size.
3. If the visuals tool isn't available, set the document's words in an italic blockquote instead.

## Adapting the sample

- **Text:** SVG doesn't wrap lines. At 18 px keep a full line to about 40 characters, a line beside the first letter to about 34, and 26 px between lines.
- **Size:** keep the 680-wide viewBox. For a longer or shorter document, move the lower edge of all four copies of the outline, the second fold, the closing lines and the seal together, then set the viewBox height to about 45 below the lowest point.
- **First letter:** the first letter of the text, set in the same color as the seal. The first line carries on from the second letter.
- **Seal:** the sender's wax color and one simple stamp drawn in a few lines, such as an anchor, a key or a wolf's head. No clunky figures with many parts.
- **A short message:** a narrow strip with small writing and no decorated first letter.
- **A map:** the same sheet turned wide, with coastlines and place names in the same ink.
- Put nothing in the drawing that isn't on the document itself.

## Other times

Keep the size and the way it's built, but not the sheet: from the later 1800s on it's plain white or cream paper with straight edges, no stains and no flecks. Then change what a reader of that time would see:
- **Typed or printed:** no decorated first letter and no wax. Typing (from the later 1800s on) is `'Courier New', monospace` with a loose pen signature. Print is `Georgia, serif` under a heading and a thin rule. A letterhead, a stamp or a postmark does the seal's work.
- **A telegram:** a narrow sheet, a printed heading, typed capitals.
- **A newspaper:** greyer paper, narrow columns, one heavy headline.
- **A note by hand:** plain or lined paper, a plain hand (`'Caveat', cursive`, with Caveat in the style line's import in place of Almendra), nothing decorated.
- **A screen** (a phone, a terminal, a ship's console): no paper at all. One dark rounded panel with a thin frame, a sans or monospace font, and one accent color.

## The sample

```svg
<svg width="100%" viewBox="0 0 680 630" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Sample harbor notice on old paper with a red wax seal</title>
<desc>A handwritten notice listing the daily toll for ships at the north pier, on folded old paper with an illuminated first letter and a wax seal stamped with an anchor.</desc>
<style>@import url('https://fonts.googleapis.com/css2?family=Almendra:ital,wght@0,400;0,700;1,400&display=swap');.ink{font-family:'Almendra',Georgia,serif;fill:#3a2414}</style>
<defs>
<clipPath id="sheet"><path d="M122 46 L150 42 L186 45 L228 41 L270 44 L318 40 L362 44 L404 41 L448 45 L492 41 L530 44 L558 47 L561 84 L557 128 L562 170 L558 214 L561 262 L557 306 L562 352 L558 398 L561 440 L557 486 L561 530 L556 572 L520 577 L478 573 L434 578 L390 574 L344 579 L300 574 L256 578 L212 573 L170 578 L126 573 L119 530 L123 486 L118 440 L122 396 L117 350 L122 304 L118 258 L123 212 L118 168 L122 124 L118 84 Z"/></clipPath>
<pattern id="grain" width="58" height="46" patternUnits="userSpaceOnUse"><path d="M4 8 l9 1 M27 5 l5 -1 M44 14 l8 1 M12 23 l6 -1 M33 27 l10 1 M2 37 l7 1 M23 41 l5 0 M47 36 l6 -1" fill="none" stroke="#a87f45" stroke-width="0.7" opacity="0.38"/><circle cx="19" cy="14" r="0.8" fill="#8f6a36" opacity="0.4"/><circle cx="40" cy="20" r="0.6" fill="#8f6a36" opacity="0.4"/><circle cx="9" cy="30" r="0.7" fill="#8f6a36" opacity="0.35"/><circle cx="52" cy="43" r="0.8" fill="#8f6a36" opacity="0.35"/></pattern>
</defs>
<path transform="translate(4 5)" d="M122 46 L150 42 L186 45 L228 41 L270 44 L318 40 L362 44 L404 41 L448 45 L492 41 L530 44 L558 47 L561 84 L557 128 L562 170 L558 214 L561 262 L557 306 L562 352 L558 398 L561 440 L557 486 L561 530 L556 572 L520 577 L478 573 L434 578 L390 574 L344 579 L300 574 L256 578 L212 573 L170 578 L126 573 L119 530 L123 486 L118 440 L122 396 L117 350 L122 304 L118 258 L123 212 L118 168 L122 124 L118 84 Z" fill="#8a6536"/>
<g clip-path="url(#sheet)">
<rect x="110" y="34" width="460" height="552" fill="#ecd7a6"/>
<rect x="110" y="231" width="460" height="170" fill="#c79f5e" opacity="0.13"/>
<ellipse cx="520" cy="96" rx="58" ry="34" fill="#c49a57" opacity="0.2"/>
<ellipse cx="150" cy="520" rx="52" ry="60" fill="#c49a57" opacity="0.18"/>
<ellipse cx="390" cy="566" rx="90" ry="22" fill="#c49a57" opacity="0.18"/>
<rect x="110" y="34" width="460" height="552" fill="url(#grain)"/>
<path d="M122 46 L150 42 L186 45 L228 41 L270 44 L318 40 L362 44 L404 41 L448 45 L492 41 L530 44 L558 47 L561 84 L557 128 L562 170 L558 214 L561 262 L557 306 L562 352 L558 398 L561 440 L557 486 L561 530 L556 572 L520 577 L478 573 L434 578 L390 574 L344 579 L300 574 L256 578 L212 573 L170 578 L126 573 L119 530 L123 486 L118 440 L122 396 L117 350 L122 304 L118 258 L123 212 L118 168 L122 124 L118 84 Z" fill="none" stroke="#a5783c" stroke-width="16" opacity="0.28"/>
<path d="M122 46 L150 42 L186 45 L228 41 L270 44 L318 40 L362 44 L404 41 L448 45 L492 41 L530 44 L558 47 L561 84 L557 128 L562 170 L558 214 L561 262 L557 306 L562 352 L558 398 L561 440 L557 486 L561 530 L556 572 L520 577 L478 573 L434 578 L390 574 L344 579 L300 574 L256 578 L212 573 L170 578 L126 573 L119 530 L123 486 L118 440 L122 396 L117 350 L122 304 L118 258 L123 212 L118 168 L122 124 L118 84 Z" fill="none" stroke="#8a6030" stroke-width="5" opacity="0.4"/>
<path d="M110 231 L570 231" stroke="#a37c46" stroke-width="1" opacity="0.65"/>
<path d="M110 232.4 L570 232.4" stroke="#fbf0d2" stroke-width="1.4" opacity="0.85"/>
<path d="M110 401 L570 401" stroke="#a37c46" stroke-width="1" opacity="0.65"/>
<path d="M110 402.4 L570 402.4" stroke="#fbf0d2" stroke-width="1.4" opacity="0.85"/>
</g>
<text class="ink" x="340" y="88" text-anchor="middle" font-size="17" font-style="italic">By order of</text>
<text class="ink" x="340" y="118" text-anchor="middle" font-size="27" font-weight="700">the Harbor Master</text>
<path d="M238 140 C274 130 304 150 340 140 C376 130 406 150 442 140" fill="none" stroke="#3a2414" stroke-width="1.3"/>
<circle cx="340" cy="140" r="2.6" fill="#7f2a24"/>
<rect x="158" y="176" width="54" height="52" rx="2" fill="#7f2a24"/>
<rect x="162" y="180" width="46" height="44" fill="none" stroke="#d9b45c" stroke-width="1.2"/>
<path d="M165 220 q6 -9 1 -18 M205 184 q-7 6 -3 15" fill="none" stroke="#d9b45c" stroke-width="1.2"/>
<text x="185" y="218" text-anchor="middle" font-size="44" font-weight="700" font-family="Almendra, Georgia, serif" fill="#f3e3bd">L</text>
<g font-size="18">
<text class="ink" x="222" y="196">et it be known to every shipmaster</text>
<text class="ink" x="222" y="222">lying at the north pier that a toll</text>
<text class="ink" x="160" y="250">is owed for each day a hull is tied</text>
<text class="ink" x="160" y="276">there: one coin for a fishing boat, two</text>
<text class="ink" x="160" y="302">for a trader, and three for any greater</text>
<text class="ink" x="160" y="328">ship.</text>
<text class="ink" x="160" y="366">The toll is paid at the customs house</text>
<text class="ink" x="160" y="392">before the evening bell. No cargo leaves</text>
<text class="ink" x="160" y="420">the quay until it is paid and the hold</text>
<text class="ink" x="160" y="446">has been seen.</text>
</g>
<text class="ink" x="160" y="494" font-size="16" font-style="italic">Set down at the customs house,</text>
<text class="ink" x="160" y="515" font-size="16" font-style="italic">on the ninth day of October</text>
<path d="M162 546 C176 526 186 556 202 538 C212 526 218 552 232 540 C248 528 258 550 292 534" fill="none" stroke="#3a2414" stroke-width="1.7" stroke-linecap="round"/>
<path d="M458 538 L447 588 L461 579 L471 590 L476 540 Z" fill="#8f352d"/>
<path d="M478 540 L484 588 L495 577 L508 584 L496 536 Z" fill="#772b25"/>
<path d="M476 463 C488 461 501 466 508 475 C517 482 520 494 518 506 C521 519 514 532 503 539 C494 548 480 550 469 547 C455 548 443 540 438 529 C431 518 432 504 437 494 C440 481 451 470 463 467 C467 464 471 463 476 463 Z" fill="#7f2a24"/>
<path d="M443 500 C446 484 459 472 475 470" fill="none" stroke="#d9978a" stroke-width="3" stroke-linecap="round" opacity="0.7"/>
<path d="M511 512 C509 528 496 540 480 542" fill="none" stroke="#4a1512" stroke-width="3.5" stroke-linecap="round" opacity="0.55"/>
<circle cx="477" cy="506" r="30" fill="#963a31" stroke="#5e1d18" stroke-width="1.6"/>
<g fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
<path transform="translate(1.2 1.4)" d="M477 490 L477 526 M467 496 L487 496 M461 512 Q463 526 477 526 Q491 526 493 512 M457 516 L461 510 L466 515 M488 515 L493 510 L497 516 M473 486 A4 4 0 1 0 481 486 A4 4 0 1 0 473 486" stroke="#d9978a" opacity="0.75"/>
<path d="M477 490 L477 526 M467 496 L487 496 M461 512 Q463 526 477 526 Q491 526 493 512 M457 516 L461 510 L466 515 M488 515 L493 510 L497 516 M473 486 A4 4 0 1 0 481 486 A4 4 0 1 0 473 486" stroke="#4a1512"/>
</g>
</svg>
```
