import { mount } from '@vue/test-utils'
import { expect, it } from 'vitest'
import TextInput from './TextInput.vue'

it('keeps only what belongs to a price when text is pasted', async () => {
  const wrapper = mount(TextInput, { props: { modelValue: '', numeric: 'decimal' } })
  const input = wrapper.get('input')

  // setValue puts the text into the <input> and fires its input event, which is what a paste does.
  await input.setValue('-$18,500.509')

  // The minus sign is gone too: a negative price cannot be entered at all.
  expect(input.element.value).toBe('18500.50')
  expect(wrapper.emitted('update:modelValue')).toEqual([['18500.50']])
})
