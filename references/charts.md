# Charts

## Chart Type Selection

### When to use
Use this skill first, before you build anything. You have a table of numbers and a point to make, but you are not sure whether it should be a bar, a line, a scatter, a waterfall, or something else. Run this skill to convert "what data do I have" plus "what am I trying to say" into one defensible chart type.

### What it does
It returns a single recommended chart type, a short reason tied to your message, and two runner-up options with the trade-offs. It also flags when a chart is the wrong tool and a table or a single number would land better. The output is structured so you can drop the recommendation straight into the build step.

### Method
The skill runs a message-first decision tree. The driving question is never "what does the data look like" alone. It is "what is the one sentence the audience should remember, and which encoding proves that sentence fastest."

Step 1. State the message in one sentence.
Force the message into a single declarative claim, for example "European margin fell while volume held" or "two segments drive eighty percent of revenue." If you cannot write the sentence, stop. The chart cannot be chosen until the claim exists.

Step 2. Classify the claim into one of six message types.
- Comparison across categories (which is bigger, ranking).
- Change over time (trend, growth, inflection).
- Composition (parts of a whole, mix shift).
- Relationship (correlation between two measures).
- Distribution (spread, concentration, outliers).
- Bridge (how a start value became an end value through additions and subtractions).

Step 3. Map the message type to an encoding using the tree.
- Comparison across categories: horizontal bar, sorted by value. Use a column only when the category is naturally ordered left to right.
- Ranking with many categories: horizontal bar, sorted, top items only.
- Change over time, continuous: line. Few periods and emphasis on level: column.
- Composition, single point in time, few parts: hundred percent stacked bar or a labeled breakdown. Avoid pie beyond three slices.
- Composition, change in mix over time: hundred percent stacked column or a set of stacked columns.
- Relationship between two measures: scatter. Add a third measure as bubble size only if it earns its place.
- Distribution: column histogram or a sorted dot plot.
- Bridge: waterfall.

Step 4. Apply the "can the eye decode it" filter.
Position along a common axis is the most accurate visual channel, followed by length, then angle and area. Prefer charts that use position and length. Treat area and angle (pie, bubble, treemap) as last resorts, and only when the message is "roughly how big," not "exactly how much."

Step 5. Run the disqualifiers.
- More than five lines on one chart: switch to small multiples.
- More than seven stacked segments: regroup into an "other" bucket or switch to a sorted bar of the top items.
- Two numbers being compared: a sentence or two large numbers beat any chart.
- A single value versus a target: a labeled bullet bar or one number with context, not a gauge.

Step 6. Confirm the chart restates the title.
The chosen chart must make the one-sentence message obvious within five seconds. If it does not, return to Step 2.

### Inputs
- The dataset (paste the table or describe the columns and a few rows).
- The one-sentence message, or enough context for the skill to draft it.
- The audience and the setting (board, internal working session, client read-out).
- Any constraint, for example "must fit one quadrant of a busy slide."

### Output format
A short structured recommendation:
- Message restated in one sentence.
- Message type (one of the six).
- Recommended chart type, with a one-line reason.
- Two alternatives, each with a trade-off.
- Any disqualifier that was triggered and how it was resolved.
- A note on whether a chart is even the right format.

### Example
Input: "Revenue by region for the last fiscal year. North America 120, Europe 80, Asia 60, Latin America 18. I want to show that North America dominates."

Output:
- Message: North America generates the majority of regional revenue.
- Message type: comparison across categories.
- Recommended: horizontal bar, sorted descending, North America on top, value labels at the bar ends.
- Alternative 1: column chart. Trade-off, region names get cramped or rotated.
- Alternative 2: hundred percent stacked bar. Trade-off, it shifts the message to share of total rather than absolute size.
- Disqualifier check: only four categories, so no "other" bucket needed.
- Note: a chart is justified because the audience should compare four values at a glance.

## Chart-to-Message Mapper

### When to use
Use this when you have a correct chart that does not communicate, for example a default Excel chart pasted onto a slide. Use it when a reader has to study a chart to find the point. Use it after exhibit selection, to finish the exhibit so the message is unmissable.

### What it does
It transforms a neutral chart into a persuasive exhibit. It attaches the message as a title, directs the eye to the single insight, labels only what matters, and strips the chart junk so the data carries the argument by itself.

### Method
The principle is that an exhibit should make its point in under five seconds, with no narration needed.

1. Write the takeaway as the chart title. The chart gets the action title, not "Revenue by region". The title states the conclusion the chart proves.

2. Pick the one thing to see. Decide the single element the reader must notice, one bar, one inflection, one gap. Everything else exists only as context.

3. Use color as a pointer, not decoration. Mute the whole chart to one neutral tone and apply a single accent color to the one element that carries the message. Do not give every series a different bright color; that hides the point.

4. Label directly. Put data labels on the elements that matter and remove the rest. Replace a legend with labels placed next to the lines or bars they name. Direct labels beat a legend the reader must decode.

5. Add the reference line. Draw the benchmark, target, or prior period as a thin line so the audience sees the comparison, not just the level.

6. Annotate the insight. Add one short callout near the highlight that states the so-what in a few words, with a thin leader line to the element. One annotation, not five.

7. Strip chart junk. Remove gridlines (or fade to faint), remove the chart border, remove redundant axis titles, drop decimal places that do not matter, remove 3D and shadows. Keep the axis the reader actually needs.

8. Order for meaning. Sort bars by value unless time order is the point. An unsorted bar chart wastes the reader's effort.

9. Re-read against the title. Cover the title and ask whether the chart still implies it. If not, the highlight or the data is not doing the job.

### Inputs
- The raw chart or its underlying numbers.
- The intended message (the action title).
- The benchmark or comparison to show.

### Output format
Return a finishing spec: the chart title, the element to highlight and in which accent, which labels to keep and which to drop, the reference line to add, the one annotation text, and the list of chart junk to remove. If the chart cannot support the title, say so.

### Example
Raw: a multicolor clustered bar chart of cost per unit across eight sites, full legend, gridlines.
Mapped: title "Two sites cost double the network average"; all bars gray except the two outliers in accent; average drawn as a thin reference line; data labels only on the two outliers; legend removed; gridlines faded; one annotation "Both are pre-2010 plants".

## Color Encoding for Data

### When to use
Use this on any chart once it is built and labeled. Color is the most misused element of a chart. Done well, it makes the message jump out before the reader reads a word. Done badly, it turns a chart into a rainbow that hides the point.

### What it does
It returns a color plan: the base palette, which element gets the accent, the palette type for the data (categorical, sequential, or diverging), and an accessibility check. The plan ties every color to a reason.

### Method
Step 1. Start from one color, add color only to mean something.
The default is a single muted color for all marks. Add a second color only to encode a real distinction: the focus category, increases versus decreases, above versus below target. Color with no meaning is decoration and should be removed.

Step 2. Use preattentive contrast to direct attention.
The eye locks onto the one element that differs in color before conscious reading begins. Exploit this: gray every mark except the one the message names, and give that one the accent color. A single accent bar in a field of gray is read faster than any label.

Step 3. Choose the palette type by data type.
- Categorical data (regions, products): distinct hues of similar saturation, kept to a small set. Reuse the same hue for the same category across all charts in the deck.
- Sequential data (low to high of one measure): a single hue ramping from light to dark. Darker means more.
- Diverging data (below to above a midpoint): two hues meeting at a neutral middle, for example blue to gray to orange around a target. Use only when there is a meaningful midpoint.

Step 4. Limit the number of colors.
Keep categorical palettes to about five or six distinguishable colors. Beyond that, hues blur together. If you have more categories, group them or use position and labels instead of color to distinguish them.

Step 5. Tie colors to the deck brand.
Use the deck's primary and accent colors. The chart should look native to the brand, not like a generic Excel palette. Map the brand primary to the base series and the brand accent to the highlighted element.

Step 6. Keep color consistent across the deck.
If region North is blue on one chart, it is blue on every chart. Consistent encoding lets the reader carry meaning from slide to slide without relearning the legend.

Step 7. Check accessibility and print.
Ensure the palette is distinguishable for color-vision deficiency: do not rely on red versus green alone; pair color with position, labels, or texture. Check that the chart still reads in grayscale, since decks get printed. Maintain enough contrast between marks and background.

Step 8. Build it native in PowerPoint.
Set each series and data point color in the native chart's Format pane using theme colors, so the colors update if the brand theme changes and the chart stays editable.

### Inputs
- The chart and what each color would distinguish.
- The data type (categorical, sequential, diverging).
- The element the message highlights.
- The deck brand primary and accent colors.

### Output format
- The base color and the rule for when a second color appears.
- The accent assignment (which element, why).
- The palette type and the specific palette.
- The cross-deck consistency note.
- The accessibility and grayscale check.

### Example
Input: bar chart of margin by product, eight products, message is that two products drag the average down.

Output:
- Base color: all bars muted brand blue.
- Accent: the two low-margin products in brand accent color; the rest gray-blue.
- Palette type: categorical is not needed here; this is single-measure highlighting.
- Consistency: keep these product colors identical on every chart in the deck.
- Accessibility: the accent is distinguishable in grayscale and paired with direct labels, not color alone.
- Build: set the two highlighted bars' fill to the theme accent in the Format pane.

## Data-Ink Reducer

### When to use
Use this when a chart or slide looks busy, heavy, or cluttered without being more informative. Use it on inherited templates loaded with gridlines, borders, fills, and shadows. Use it as the last pass on any exhibit before review.

### What it does
It removes every mark that does not carry information, raising the share of ink that actually represents data. The result is lighter, faster to read, and more credible, because nothing distracts from the numbers.

### Method
The data-ink ratio is the proportion of a graphic's ink devoted to data rather than decoration. The goal is to maximize it without erasing useful context.

1. Inventory the ink. List every visual element on the exhibit: bars, lines, gridlines, borders, fills, shadows, legends, axis titles, tick marks, background, icons. Mark each as data ink (represents a value) or non-data ink (decoration or redundant structure).

2. Erase non-data ink first. Remove drop shadows, 3D effects, gradient fills, heavy borders, and background fills. These never carry information and always add visual weight.

3. Erase redundant data ink. If the same value is shown twice, keep one. A bar already shows magnitude, so the axis can be light and the data label can replace gridlines. Choose either gridlines or data labels, rarely both.

4. Lighten what remains. Fade gridlines to a faint tone or remove them. Thin the axis lines. Reduce tick marks to the few the reader needs. Use a single muted palette plus one accent.

5. Cut decimal noise. Round numbers to the precision that matters. "12 percent" beats "12.3847 percent" on a slide.

6. Replace legends with direct labels. A legend forces a lookup. Label series in place.

7. Reduce, do not amputate. Keep the reference line, the one annotation, and the labels that carry the message. The goal is clarity, not minimalism for its own sake. An exhibit that is too bare loses the comparison the reader needs.

8. Compare before and after. Hold the cleaned version against the original. The point should now be faster to find. If anything got harder to read, restore that element.

### Inputs
- The chart or slide to clean.
- The message the exhibit must preserve.

### Output format
Return two lists: ink to remove (with why), and ink to lighten or keep (with why). Then return a one-line statement of what the cleaned exhibit now lets the reader see faster. Note any element that must stay despite looking like decoration.

### Example
Original: column chart with dark gridlines, gray plot background, blue gradient bars, drop shadow, legend, axis titles on both axes.
Remove: gridlines, plot background, gradient, shadow, redundant y-axis title.
Lighten: keep one faint reference line, replace legend with direct labels, round labels to whole numbers.
Result: the reader sees the rising trend and the one outlier immediately, with no decoration competing for attention.

## Waterfall and Bridge Charts

### When to use
Use this when the message is "how did we get from A to B." A waterfall, also called a bridge, decomposes a change into its drivers: opening value, a sequence of positive and negative moves, and the closing value. It is the standard chart for profit bridges, variance analysis, headcount changes, and price-volume-mix.

### What it does
It returns a fully specified waterfall: the bar sequence, which bars are totals versus deltas, the floating-bar construction, color rule for increases and decreases, connector lines, and labeling. It makes the drivers of a change legible at a glance.

### Method
Step 1. Define the start, the end, and the drivers.
List the opening value, each driver that moves it (with sign and size), and the closing value. The drivers must sum from opening to closing exactly. If they do not, there is a missing bridge item; surface it as an explicit "other" or "unexplained" bar rather than hiding the gap.

Step 2. Order the drivers deliberately.
Order tells a story. Common orders are largest driver first, or a logical sequence (volume, then price, then mix, then cost). Group all increases then all decreases only if that aids the narrative. Keep the order stable if you show the same bridge across periods.

Step 3. Construct the floating bars.
A waterfall is built from a stacked column chart where an invisible base bar lifts each delta to its correct floating height. The opening and closing bars rest on the zero baseline. Each delta bar floats: its base equals the running cumulative total before the move. Set the base series fill to no fill so only the delta bars show.

Step 4. Color by direction.
Use one color for increases, a second for decreases, and a third neutral color for the opening and closing total bars. Keep the increase and decrease colors consistent with the rest of the deck. The accent color is best reserved for the single most important driver or the closing value.

Step 5. Add connector lines.
Thin horizontal connectors link the top of one bar to the base of the next. They guide the eye along the cumulative path and make the bridge read as one flow rather than disconnected bars. Keep them light gray.

Step 6. Label every bar with its value and sign.
Show the value on each delta bar with an explicit plus or minus. Label the opening and closing totals clearly. The signed labels let the reader verify the arithmetic.

Step 7. Validate the math.
Confirm opening plus the signed deltas equals closing. A waterfall that does not reconcile is worse than no chart. State the reconciliation in one line.

Step 8. Build native in PowerPoint.
Insert a stacked column chart, structure the worksheet with a base series and a delta series (or separate increase and decrease columns), set the base fill to none, add connectors, and label. Everything stays editable.

### Inputs
- Opening value, closing value, and each driver with sign and magnitude.
- The intended order of drivers.
- The single driver or total to emphasize, if any.
- The deck's increase and decrease colors.

### Output format
- The ordered bar sequence (opening, deltas, closing).
- Which bars are totals versus floating deltas.
- The base-series construction note.
- Color rule for increases, decreases, totals, and the accent bar.
- Connector and label plan.
- The reconciliation check (opening plus deltas equals closing).

### Example
Input: operating profit bridge, opening 100, volume plus 18, price plus 9, cost minus 22, mix minus 5, closing 100.

Output:
- Sequence: Opening 100, Volume +18, Price +9, Cost -22, Mix -5, Closing 100.
- Totals: Opening and Closing rest on zero; the four drivers float.
- Base series: invisible base equals the running cumulative before each delta.
- Color: increases blue, decreases gray-blue, totals neutral; Cost in accent color as the largest decrease.
- Connectors: light gray lines linking each bar to the next.
- Reconciliation: 100 + 18 + 9 - 22 - 5 = 100, confirmed.
