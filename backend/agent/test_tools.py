import json
from tools import categorize_email, draft_reply, flag_urgent

sample_subject = "Re: contract review — need this back today"
sample_body = "Hi, following up — can you send the signed contract back by 5pm? Client is waiting."
voice_sample = "Hey! Sounds good, I'll get to that shortly. Thanks for the heads up."

category = json.loads(categorize_email.invoke({"subject": sample_subject, "body": sample_body}))
print("Category:", category)

draft = json.loads(draft_reply.invoke({
    "subject": sample_subject, "body": sample_body,
    "category": category["category"], "voice_sample": voice_sample,
}))
print("Draft:", draft)

urgency = json.loads(flag_urgent.invoke({
    "subject": sample_subject, "body": sample_body, "category": category["category"],
}))
print("Urgent:", urgency)