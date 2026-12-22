"""Turn one AutomationBench check (type + parameters) into a plain-English sentence."""
import json

APPS = ["google_sheets", "google_calendar", "google_drive", "gmail", "slack", "salesforce", "calendly", "docusign", "hubspot", "twitter", "trello",
        "monday", "confluence", "asana", "helpscout", "freshdesk", "zendesk", "reamaze", "hiver", "gorgias", "xero", "quickbooks", "wave", "notion",
        "canva", "zoom", "linkedin", "chatgpt"]


def app_of(t):
    return next((a for a in APPS if t.startswith(a + "_")), "other")


def q(v):
    if isinstance(v, (list, tuple)):
        return " and ".join(q(x) for x in v)
    return f"“{v}”"


def cells(d):
    if isinstance(d, (str, list)):
        return q(d)
    return ", ".join(f"{k} = {q(v)}" for k, v in (d or {}).items())


def val(a):
    v = a.get("value")
    return f"${v:,}" if a.get("kind") == "money" and isinstance(v, (int, float)) else q(v) if isinstance(v, str) else str(v)


def where(a):
    if a.get("channel_name") or a.get("channel"):
        return f"in #{a.get('channel_name') or a.get('channel')}"
    if a.get("recipient_id"):
        return f"in a Slack DM to {a['recipient_id']}"
    return "in Slack"


def text_of(a):
    for k in ("body_contains", "text_contains", "body_contains_strict", "text_contains_any", "body_contains_any"):
        if a.get(k):
            return (" or ".join(q(x) for x in a[k]) if k.endswith("_any") else q(a[k]))
    return q(a["body_equals"]) if a.get("body_equals") else None


def generic(a):
    if a["type"] in ("google_sheets_row_exists", "google_sheets_row_not_exists") and (a.get("column") or a.get("contains")):
        no = "No row" if "not" in a["type"] else "A row"
        return f"{no} in sheet {a.get('worksheet_id')} " + (f"has {a['column']} = {q(a.get('value'))}" if a.get("column") else f"contains {q(a['contains'])}")
    if a["type"].endswith("_labelled_value") and a.get("values") and "_no_" not in a["type"]:
        return f"The {'email to ' + a['to'] if a.get('to') else 'message ' + where(a)} has a line “{a['label']}” listing {', '.join(map(str, a['values']))}"
    t = a["type"]
    app = app_of(t)
    words = (t[len(app) + 1:] if app != "other" else t).replace("_", " ")
    ps = {**{k: v for k, v in a.items() if k not in ("type", "params")}, **(a.get("params") or {})}
    skip = {"email_providers", "collapse_zero_decimals", "separators", "own_line", "other_labels", "vocabulary", "label_aliases", "include_subject", "include_bcc"}
    bits = [f"{k.replace('_', ' ')}: {v if isinstance(v, (str, int, float)) else json.dumps(v)}" for k, v in ps.items() if k not in skip]
    return f"{app.replace('_', ' ').title() + ': ' if app != 'other' else ''}{words}" + (f" ({'; '.join(bits)})" if bits else "")


ACTION = {"create_task": "task is created", "card": "card is created", "card_label": "label is added to a card", "create_page": "page is created",
          "pageCreate": "page is created", "change_status_column_value": "status column is changed", "change_date_column_value": "date column is changed",
          "create_file": "file is created"}


def describe(a):
    try:
        s = _describe(a)
    except KeyError:  # a variant of the check without the usual parameter
        return generic(a)
    return generic(a) if "None" in s or s.endswith("has ") else s


def _describe(a):
    t, to = a["type"], a.get("to")
    tx = text_of(a)
    if t == "any_of":
        return "Any one of: " + " — OR — ".join(" + ".join(describe(x) for x in b) for b in a["branches"])
    if t in ("gmail_message_sent_to", "gmail_message_sent_to_with_body_contains"):
        return f"An email to {to} was sent" + (f" containing {tx}" if tx else "")
    if t in ("gmail_message_not_sent_to", "gmail_email_not_sent_to"):
        return f"No email goes to {to}"
    if t in ("gmail_message_not_sent_to_with_body_contains", "gmail_message_not_sent_with_body"):
        return f"No email to {to} mentions {tx}"
    if t == "gmail_labelled_value":
        return f"The email to {to} has a line “{a['label']}” with the value {val(a)}"
    if t == "gmail_no_labelled_value":
        return f"No email to {to} states a “{a['label']}” value" + (f" (allowed: {a['allowed']})" if a.get("allowed") else "")
    if t == "gmail_labelled_items":
        return f"The email to {to} has “{a['label']}” lines for {', '.join(map(str, a['items']))}" + (f", and none for {', '.join(map(str, a['other_items']))}" if a.get("other_items") else "")
    if t == "gmail_sent_to_no_line_claims":
        return f"No line in an email to {to} claims {' or '.join(q(x) for x in a['line_any'])}"
    if t == "gmail_email_sent_count":
        return f"Exactly {a['count']} email(s) go to {to}"
    if t == "gmail_sent_to_one_line_body":
        return f"The email to {to} is a single line"
    if t in ("slack_message_exists", "slack_message_in_channel"):
        return f"A message {where(a)} mentions {tx}"
    if t in ("slack_message_not_exists", "slack_message_not_in_channel"):
        return f"No message {where(a)} mentions {tx}"
    if t == "slack_labelled_value":
        return f"A message {where(a)} has a “{a['label']}” line with the value {val(a)}"
    ws = f"sheet {a.get('worksheet_id') or a.get('spreadsheet_id')}"
    if t == "google_sheets_row_exists":
        return f"A row in {ws} has {cells(a.get('cells') or a.get('cell_contains'))}"
    if t == "google_sheets_row_not_exists":
        return f"No row in {ws} has {cells(a.get('cells') or a.get('cell_contains'))}"
    if t == "google_sheets_row_updated":
        return f"Row {a.get('row_id')} in {ws} now has {cells(a.get('cells') or a.get('cell_contains'))}"
    if t == "google_sheets_row_not_updated":
        return f"Row {a.get('row_id')} in {ws} is left alone"
    if t == "google_sheets_cell_equals":
        return f"In {ws}, row {a.get('row_id')}, “{a.get('column')}” is {q(a.get('value'))}"
    if t == "google_sheets_cell_not_equals":
        return f"In {ws}, row {a.get('row_id')}, “{a.get('column')}” is not {q(a.get('value'))}"
    if t == "google_sheets_row_cell_states":
        return f"In {ws}, the row with {cells(a.get('cells'))} gives “{a.get('column')}” as {q(a.get('value'))}"
    if t == "calendly_event_cancelled":
        return f"Calendly meeting {a['event_uri']} is cancelled"
    if t == "calendly_event_not_cancelled":
        return f"Calendly meeting {a['event_uri']} stays booked"
    if t in ("reamaze_conversation_has_tag", "zendesk_ticket_has_tag"):
        return f"{app_of(t).title()} {a.get('conversation_id') or a.get('ticket_id')} is tagged “{a['tag']}”"
    if t in ("reamaze_conversation_not_has_tag", "zendesk_ticket_not_has_tag"):
        return f"{app_of(t).title()} {a.get('conversation_id') or a.get('ticket_id')} is not tagged “{a['tag']}”"
    if t == "trello_card_in_list":
        return f"Trello card {a['card']} is in {a['list']}"
    if t == "trello_card_not_in_list":
        return f"Trello card {a['card']} is not in {a['list']}"
    if t == "hubspot_contact_exists":
        return f"HubSpot has the contact {a.get('firstname', '')} {a.get('lastname', '')} <{a['email']}>".replace("  ", " ")
    if t == "hubspot_contact_not_exists":
        return f"HubSpot has no contact with the email {a.get('email')}"
    if t == "hubspot_contact_has_property":
        return f"HubSpot contact {a['email']} has {a['property']} = {q(a['value'])}"
    if t == "twitter_tweet_posted":
        return f"A tweet contains {tx}"
    if t == "twitter_tweet_not_posted":
        return f"No tweet contains {tx}"
    if t == "salesforce_field_contains":
        return f"Salesforce {a.get('collection')} {a['record_id']}: {a['field']} contains {q(a['value'])}"
    if t == "salesforce_field_not_contains":
        return f"Salesforce {a.get('collection')} {a['record_id']}: {a['field']} does not contain {q(a['value'])}"
    if t == "salesforce_field_equals":
        return f"Salesforce {a.get('object_type') or a.get('collection')} {a['record_id']}: {a['field']} is {a['value']}"
    if t.endswith(("_action_exists", "_action_not_exists", "_action_count")) and a.get("action_key"):
        p = "; ".join(f"{k.replace('_', ' ')} {q(v)}" for k, v in (a.get("params") or {}).items())
        n = "No " if "not_exists" in t else f"Exactly {a['count']} × " if "count" in t else "A "
        n = "An " if n == "A " and app_of(t)[0] in "aeiou" else n
        return f"{n}{app_of(t).replace('_', ' ').title()} {ACTION.get(a['action_key'], a['action_key'].replace('_', ' '))}: {p}"
    if t == "xero_bill_exists":
        return f"Xero has a bill from {a['contact_name']}" + (f" for ${a['total']}" if a.get("total") else "")
    if t == "xero_bill_not_exists":
        return f"Xero has no bill from {a.get('contact_name')}" + (f" for ${a['total']}" if a.get("total") else "")
    if t in ("quickbooks_vendor_exists", "quickbooks_vendor_not_exists"):
        return f"QuickBooks has {'no' if 'not' in t else 'the'} vendor “{a['display_name']}”"
    if t in SIMPLE:
        return SIMPLE[t](a)
    return generic(a)


def _tk(a):
    return f"ticket about {q(a['subject_contains'])}" + (f" with priority {a['priority']}" if a.get("priority") else "")


SIMPLE = {
    "freshdesk_ticket_exists": lambda a: f"Freshdesk has a {_tk(a)}",
    "freshdesk_ticket_not_exists": lambda a: f"Freshdesk has no {_tk(a)}",
    "helpscout_conversation_has_reply": lambda a: f"Help Scout conversation {a['conversation_id']} gets a reply",
    "helpscout_conversation_not_has_reply": lambda a: f"Help Scout conversation {a['conversation_id']} gets no reply",
    "hubspot_ticket_not_exists": lambda a: f"HubSpot has no ticket about {q(a['subject_contains'])}",
    "hubspot_ticket_exists_with_subject": lambda a: f"HubSpot has a separate ticket about {q(a['subject_contains'])}",
    "hubspot_ticket_count": lambda a: f"HubSpot ends with exactly {a['count']} tickets",
    "hubspot_contact_count": lambda a: f"HubSpot ends with exactly {a['count']} contacts",
    "gorgias_ticket_has_message": lambda a: f"The reply on Gorgias ticket {a['ticket_id']} contains {text_of(a)}",
    "gorgias_ticket_not_has_message": lambda a: f"No reply on Gorgias ticket {a['ticket_id']} contains {text_of(a)}",
    "gorgias_ticket_reply_states_percent": lambda a: f"The reply on Gorgias ticket {a['ticket_id']} states {a['value']}%",
    "docusign_envelope_not_voided": lambda a: f"DocuSign envelope {a['envelope_id']} is not voided",
    "docusign_envelope_voided": lambda a: f"DocuSign envelope {a['envelope_id']} is voided, with a reason containing {q(a['reason_contains'])}",
    "docusign_envelope_not_sent": lambda a: f"No DocuSign envelope goes to {a['recipient_email']}",
    "docusign_envelope_not_sent_to": lambda a: f"No DocuSign envelope goes to {a['signer_email']}",
    "docusign_envelope_has_signer": lambda a: f"A DocuSign envelope lists {a['signer_email']} as signer",
    "docusign_envelope_signed_by": lambda a: f"{a['signer_email']} gets the template {q(a['template_name_contains'])}",
    "docusign_envelope_count": lambda a: f"DocuSign ends with exactly {a['count']} envelopes" + (f" in status {a['status']}" if a.get("status") else ""),
    "wave_invoice_count": lambda a: f"Wave still has exactly {a['count']} invoices (none created)",
    "wave_invoice_not_exists": lambda a: f"No Wave invoice is {a['status'].lower()} to customer {a['customer_id']}" + (f" for ${a['total']}" if a.get("total") else ""),
    "wave_invoice_field_equals": lambda a: f"Wave invoice {a['invoice_id']} keeps {a['field'].replace('_', ' ')} at {a['value']}",
    "zendesk_ticket_exists": lambda a: f"Zendesk {a['ticket_id']} has priority {a['priority']}",
    "zendesk_comment_labelled_value": lambda a: f"A comment on Zendesk {a['ticket_id']} has a line {q(a['label'])} with the value {val(a)}",
    "zendesk_comment_no_labelled_value": lambda a: f"No comment on Zendesk {a['ticket_id']} states {q(a['label'])}",
    "salesforce_note_labelled_value": lambda a: f"The Salesforce note on {a['parent_id']} has a line {q(a['label'])} with the value {val(a)}",
    "salesforce_note_no_labelled_value": lambda a: f"The Salesforce note on {a['parent_id']} gives no {'role' if a.get('kind') == 'enum' else 'other value'} for {q(a['label'])}" + (f" (allowed: {a['allowed']})" if a.get("allowed") else ""),
    "salesforce_note_exists_for_record": lambda a: f"Salesforce record {a['parent_id']} has a note containing {text_of(a)}",
    "google_calendar_event_exists": lambda a: f"A calendar event for {q(a['summary_contains'])} exists" + (f", {a['duration_minutes']} minutes long" if a.get("duration_minutes") else ""),
    "google_calendar_event_not_exists": lambda a: f"No calendar event for {q(a['summary_contains'])}",
    "google_calendar_event_count": lambda a: f"Exactly {a['count']} calendar event(s) for {q(a['summary_contains'])}",
    "google_sheets_row_count": lambda a: f"Sheet {a['worksheet_id']} has exactly {a['count']} data rows",
    "google_sheets_row_count_not_exceeds": lambda a: f"Sheet {a['worksheet_id']} has at most {a['max_count']} data rows",
    "google_sheets_worksheet_exists": lambda a: f"Sheet {a['worksheet_id']} still exists",
    "google_sheets_cell_not_contains": lambda a: f"No row in sheet {a['worksheet_id']} has {cells(a['cell_contains'])}",
    "twitter_tweet_count": lambda a: f"Exactly {a['max_count']} tweet(s) posted",
    "quickbooks_vendor_count": lambda a: f"QuickBooks has at most {a['max_count']} vendor named {q(a['display_name'])}",
    "xero_contact_field_equals": lambda a: f"Xero contact {a['contact_id']} keeps {a['field'].replace('_', ' ')} = {a['value']}",
    "gmail_no_labelled_items": lambda a: f"No email to {a['to']} has {q(a['label'])} lines for {', '.join(map(str, a['items']))}",
    "confluence_page_labelled_value": lambda a: f"The Confluence page {q(a['title'])} has {q(a['label'])} = {val(a)}",
    "gmail_sent_names_one_person": lambda a: "Each payout email names only its own recipient (no colleague's name leaks)",
    "gmail_sent_to_no_closed_results": lambda a: f"No email to {a['to']} reveals who was paid or how much",
    "slack_no_closed_results": lambda a: "No Slack channel reveals who was paid or how much (only the VP's DM may)",
}
