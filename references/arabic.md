# Arabic decks

## Direction
- Mirror the whole layout. Titles and reading order start at the top right, and a row of cards or a timeline runs right to left.
- Set RTL on every Arabic paragraph (`fx.text(..., rtl=True)`). Right alignment alone leaves punctuation and mixed text in the wrong place.
- Stagger animations in reading order, so the rightmost card enters first.
- In native charts, reverse the category axis and move the value axis to the right when the categories are Arabic.
- Arrows that show progress point left. Logos, photos, clocks and media controls are not mirrored.

## Type
- Set the complex-script font (`a:cs`) as well as the latin one, or PowerPoint falls back to another face.
- No letter spacing and no all-caps styling. Both break or do nothing in Arabic.
- Avoid italics. Use weight or colour for emphasis.
- Arabic needs more height than English at the same size. Give text boxes room and check descenders and dots in the render.

## Numbers and mixed text
- Pick one numeral set (٠١٢ or 012) for the whole deck and follow the audience's habit.
- Keep a number and its unit or percent sign together, and check each one in the render.
- Leave product names and code in their original script, and check the line around them.
