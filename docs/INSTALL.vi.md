# Hướng dẫn cài đặt BA Assistant

## 1. Chuẩn bị

- Claude Code: tab **Code** trong app Claude desktop, hoặc lệnh `claude` trong terminal.
- Python 3.8 trở lên và git.
  - macOS: chạy `xcode-select --install` là có cả hai.
  - Windows: `winget install Python.Python.3.12` và `winget install Git.Git`, sau đó mở lại app Claude.

## 2. Cài plugin

Gõ lần lượt hai dòng này trong Claude Code:

```
/plugin marketplace add thanhngoc541/ba-assistant
/plugin install ba@ba-assistant
```

Mở phiên mới (hoặc chạy `/reload-plugins`) để các lệnh `/ba:...` xuất hiện.

## 3. Chạy `/ba:setup`

Lệnh này in ra checklist: cái gì đã chạy, cái gì còn thiếu, kèm các bước cài cho từng connection bị thiếu. Sửa xong bạn báo lại, plugin sẽ kiểm tra lại.

```
✅ Python 3.12
✅ git
❌ GitHub: chưa đăng nhập            → cần cho repo private
✅ Atlassian: site acme.atlassian.net
⚠️ Google Drive: chưa kết nối        → chỉ cần khi thêm Google Docs
❌ Slack: chưa kết nối               → cần cho bản tin buổi sáng
```

- ❌: thiếu và đang cần (bạn đã thêm tài liệu loại đó, hoặc đang bật bản tin).
- ⚠️: chưa kết nối nhưng chưa cần.

Xem lại checklist bất cứ lúc nào: `/ba:setup check`.

## 4. Các connection

Chỉ Python và git là bắt buộc. Những cái còn lại chỉ cần khi bạn dùng tính năng tương ứng.

| Connection | Dùng cho | Cách cài |
|---|---|---|
| GitHub | Repo private | Cài GitHub CLI (`brew install gh` hoặc `winget install GitHub.cli`), chạy `gh auth login`. Hoặc `/plugin install github@claude-plugins-official`, hoặc connector GitHub trong app Claude |
| Atlassian (Jira + Confluence) | Trang Confluence, đọc/tạo ticket Jira, bản tin | App Claude: Settings → Connectors → Atlassian → Connect. Terminal: `claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp`, mở lại Claude Code, gõ `/mcp` để đăng nhập |
| Google Drive | Google Docs, Sheets, Slides | Settings → Connectors → Google Drive → Connect. File phải được share cho tài khoản Google bạn đăng nhập |
| Slack | Bản tin Jira buổi sáng | Settings → Connectors → Slack → Connect. Bạn phải là thành viên của channel nhận bản tin |
| Artifacts | Artifact của Claude | Có sẵn trong app Claude |
| Scheduled tasks | Lịch 8:00 | Có sẵn trong app desktop (app phải đang mở lúc 8:00), hoặc `/schedule` trong Claude Code |

Bạn tự đăng nhập trong cửa sổ đăng nhập của từng dịch vụ. Plugin không bao giờ hỏi mật khẩu hay token trong chat. Nếu công ty quản lý connector, hãy nhờ admin Claude bật giúp.

Chi tiết đầy đủ (tiếng Anh): [plugins/ba/references/connections.md](../plugins/ba/references/connections.md)

## 5. Thêm tài liệu đầu tiên

```
/ba:add-source https://github.com/acme/product-docs
/ba:add-source https://acme.atlassian.net/wiki/spaces/PRD/pages/123456/Checkout
/ba:add-source ./docs/pricing-rules.md
```

Nếu tài liệu cần một connection bạn chưa có, plugin sẽ dừng lại, nói rõ thiếu cái gì và đưa các bước cài. Cài xong bạn báo lại, plugin thêm tài liệu, đọc và viết bản tóm tắt: tài liệu này là gì và nên dùng vào việc gì.

Khi tài liệu thay đổi: `/ba:sync-sources`.

## 6. Bản tin Jira lúc 8:00

Chạy `/ba:setup digest`. Plugin cho bạn xem bản tin mẫu, hỏi channel và giờ, rồi mới tạo lịch. Tắt: `/ba:setup digest off`.

## Cập nhật / gỡ

```
/plugin marketplace update ba-assistant
/plugin uninstall ba@ba-assistant
```

Thư viện tài liệu trong `~/.ba-assistant` vẫn được giữ lại khi gỡ plugin.
