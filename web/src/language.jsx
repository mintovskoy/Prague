// SPDX-License-Identifier: MPL-2.0
import React, { createContext, useContext } from 'react'

export const Locale = createContext(0)
export function L({ as: Tag = 'span', text, ...props }) {
  const i = useContext(Locale)
  return <Tag {...props} data-other={text[1 - i]}>{text[i]}</Tag>
}

export function labLabels(key) {
  return ['ru', 'en'].map(lang => key[lang])
}

export function useAltAttr(attr, text) {
  const i = useContext(Locale)
  return { [attr]: text[i], ['data-other-' + attr]: text[1 - i] }
}
