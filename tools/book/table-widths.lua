-- pandoc only gives a table column widths when its source lines are long, and
-- a table without them is set at its natural width, off the right margin if
-- need be. Give every column a share of the text width, by how much it holds.
function Table(tbl)
  local n = #tbl.colspecs
  local len = {}
  for i = 1, n do len[i] = 4 end
  local function measure(rows)
    for _, row in ipairs(rows) do
      for i, cell in ipairs(row.cells) do
        if i <= n then
          len[i] = math.max(len[i], #pandoc.utils.stringify(cell.contents))
        end
      end
    end
  end
  measure(tbl.head.rows)
  for _, body in ipairs(tbl.bodies) do measure(body.body) end
  local total = 0
  for i = 1, n do len[i] = math.min(len[i], 60); total = total + len[i] end
  for i = 1, n do tbl.colspecs[i][2] = 0.98 * len[i] / total end
  return tbl
end
