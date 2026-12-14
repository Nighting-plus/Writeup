'use strict'

const { stripHTML } = require('hexo-util')

const charBasedRange = /[\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff\u3040-\u309f\u30a0-\u30ff\uac00-\ud7af\u1100-\u11ff]/g

const countWords = text => {
  if (!text) return 0
  const charCount = (text.match(charBasedRange) || []).length
  const remaining = text.replace(charBasedRange, ' ').trim()
  const wordCount = remaining ? remaining.split(/\s+/).length : 0
  return charCount + wordCount
}

const formatCount = num => {
  if (num >= 100000) return Math.round(num / 1000) + 'k'
  return num
}

hexo.extend.helper.register('wordcount', page => {
  return formatCount(countWords(stripHTML(page.encrypt ? page.origin : page.content || '')))
})

hexo.extend.helper.register('min2read', (page, options = {}) => {
  const { cn = 300, en = 160 } = options
  const text = stripHTML(page.encrypt ? page.origin : page.content || '')
  const charCount = (text.match(charBasedRange) || []).length
  const remaining = text.replace(charBasedRange, ' ').trim()
  const words = remaining ? remaining.split(/\s+/).length : 0
  return Math.max(1, Math.ceil(charCount / cn + words / en))
})

hexo.extend.helper.register('totalcount', site => {
  if (!site || !site.posts) return 0
  let total = 0
  site.posts.forEach(post => {
    total += countWords(stripHTML(post.encrypt ? post.origin : post.content || ''))
  })
  return formatCount(total)
})
