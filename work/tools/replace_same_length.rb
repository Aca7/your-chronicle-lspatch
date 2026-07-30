#!/usr/bin/env ruby

path, old_text, new_text = ARGV
abort "usage: replace_same_length.rb FILE OLD NEW" unless path && old_text && new_text
abort "replacement must preserve byte length" unless old_text.bytesize == new_text.bytesize

data = File.binread(path)
positions = []
offset = 0
while (found = data.index(old_text, offset))
  positions << found
  offset = found + old_text.bytesize
end

abort "expected exactly one match, found #{positions.length}" unless positions.length == 1

patched = data.dup
patched[positions.first, old_text.bytesize] = new_text
File.binwrite(path, patched)
puts "patched #{path} at byte #{positions.first}: #{old_text.inspect} -> #{new_text.inspect}"
