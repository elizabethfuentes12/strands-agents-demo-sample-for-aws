from types import SimpleNamespace

import aws_cdk as cdk
from aws_cdk import assertions

from frontend import web_stack


def test_web_bucket_is_private_and_tls_only(tmp_path, monkeypatch):
    (tmp_path / "dist").mkdir()
    (tmp_path / "dist" / "index.html").write_text("<html></html>")
    (tmp_path / ".env.local").write_text("")
    monkeypatch.setattr(web_stack, "WEB_DIR", tmp_path)
    monkeypatch.setattr(web_stack, "subprocess", SimpleNamespace(run=lambda *a, **k: None))

    template = assertions.Template.from_stack(web_stack.WebStack(cdk.App(), "Web"))
    template.has_resource_properties(
        "AWS::S3::Bucket",
        {
            "PublicAccessBlockConfiguration": {
                "BlockPublicAcls": True,
                "BlockPublicPolicy": True,
                "IgnorePublicAcls": True,
                "RestrictPublicBuckets": True,
            }
        },
    )
    template.has_resource_properties(
        "AWS::S3::BucketPolicy",
        {
            "PolicyDocument": {
                "Statement": assertions.Match.array_with(
                    [
                        assertions.Match.object_like(
                            {"Effect": "Deny", "Condition": {"Bool": {"aws:SecureTransport": "false"}}}
                        )
                    ]
                )
            }
        },
    )
