export const meta = {
  name: 'would-they-use-the-assistant',
  description: 'Each perspective plays a week with one quest in a test account of its own and decides whether to use the assistant',
  phases: [{ title: 'Review' }],
}
// Playing a week spends the plan's allowance and the product's own model calls, so nothing starts without start: true.
// dir: the folder prepare.py made, its accounts created and wiped. ids: the perspectives to ask. hub: the hub version in dir/version.json.
// owner: files that say how the owner judges, read only by the reviewer of ownerId. models: the reviewers' models, taken in turn.
const { dir, ids, start, hub, owner, ownerId = 'P-002', models = ['sonnet'] } = args || {}
if (start !== true) throw new Error('A review calls models for every perspective. Pass start: true to spend it.')
if (!hub) throw new Error('Pass hub: the hub version written in version.json.')
const LEVEL = { type: 'number', enum: [0, 0.25, 0.5, 0.75, 1] }
const NAMES = ['purpose', 'understood', 'works', 'changeable', 'honest', 'worth_it']
const RATING = { type: 'object', required: NAMES, properties: Object.fromEntries(NAMES.map(n => [n, LEVEL])) }
const ISSUE = { type: 'object', required: ['severity', 'where', 'saw', 'better'], properties: { severity: { type: 'string', enum: ['stops me', 'hurts', 'small'] }, where: { type: 'string' }, saw: { type: 'string' }, better: { type: 'string' } } }
const REVIEW = { type: 'object', required: ['tried', 'seen_in_quest', 'not_tried', 'issues', 'assistant', 'usual_way', 'decision', 'feedback'], properties: {
  tried: { type: 'string', description: 'what you wrote and did over the week, at most 80 words' },
  seen_in_quest: { type: 'string', description: 'what the account held afterwards that bears on your rating, read from Quest, at most 80 words' },
  not_tried: { type: 'string', description: 'what mattered to you that this setup could not show' },
  issues: { type: 'array', maxItems: 8, items: ISSUE }, assistant: RATING, usual_way: RATING, decision: { type: 'string', enum: ['use', 'try', 'not for me', 'no'] },
  feedback: { type: 'string', description: 'one sentence, first person, at most 30 words' } } }
return (await parallel(ids.map(i => async () => {
  const model = models[parseInt(i.slice(2), 10) % models.length]
  const extra = i === ownerId && owner ? ` You stand in for the owner of this work: read ${owner.join(' and ')} for how they judge, and put nothing private from them in your answer, in your messages to the assistant or in the account.` : ''
  const v = await agent(`Read ${dir}/how_to_review.md, which says how to play the week and how to rate, and ${dir}/people/${i}.json, which says who you are, your week, your usual way, your doubt and what you would do.${extra}

Run all Python through ${dir}/run-${i}: it acts on a test account that is yours alone. A copy of the repository is in ${dir}/repo-${i}. Keep your scripts and your diary in ${dir}/work-${i}. Look at nothing else in ${dir} or outside it, install nothing and add no key. Invent every person, name, message and number; use only example.test addresses. Stop when you know. If a limit of this setup gets in your way, say so in not_tried; it is no issue of the assistant.`, { schema: REVIEW, phase: 'Review', label: `review:${i}`, model })
  return v ? { id: i, judge: model, hub, ...v } : { id: i, error: 'no review' }
}))).filter(Boolean)
