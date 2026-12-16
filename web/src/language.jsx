// SPDX-License-Identifier: MPL-2.0
import React, { createContext, useContext } from 'react'

export const Locale = createContext(0)

export function L({ as: Tag = 'span', text, ...props }) {
  const i = useContext(Locale)
  return <Tag {...props} data-other={text[1 - i]}>{text[i]}</Tag>
}
