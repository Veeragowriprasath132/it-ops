from typing import Dict, Any
import json
from app.config import settings


def summarize_insights(kpis: Dict[str, Any], trends: Dict[str, Any]) -> str:
    """Generate a rule-based summary (<=180 words)."""
    total_tickets = kpis.get("total_tickets", 0)
    sla_rate = kpis.get("sla_rate", 0)
    avg_resolution = kpis.get("avg_resolution_hours", 0)
    
    summary = f"IT Ops Summary: {total_tickets} tickets processed this period. "
    summary += f"SLA met in {sla_rate:.1%} of cases. "
    summary += f"Average resolution time: {avg_resolution:.1f} hours. "
    
    if sla_rate < 0.8:
        summary += "SLA performance needs improvement. "
    else:
        summary += "SLA targets are being met. "
    
    summary += "Recommend monitoring workload correlations for optimization."
    
    return summary[:180]  # Truncate if needed


def llm_summary(kpis: Dict[str, Any], trends: Dict[str, Any]) -> str:
    """Generate AI-powered summary using configured LLM provider."""
    if settings.llm_provider == "azure_openai":
        return _azure_openai_summary(kpis, trends)
    elif settings.llm_provider == "bedrock_claude":
        return _bedrock_claude_summary(kpis, trends)
    else:
        # Fallback to rule-based
        return summarize_insights(kpis, trends)


def _azure_openai_summary(kpis: Dict[str, Any], trends: Dict[str, Any]) -> str:
    """Generate summary using Azure OpenAI."""
    try:
        import openai
        client = openai.AzureOpenAI(
            api_key=settings.llm_api_key,
            azure_endpoint=settings.azure_openai_endpoint,
            api_version=settings.azure_openai_api_version,
        )
        
        prompt = f"""
        Analyze this IT operations data and provide a concise executive summary (<150 words):
        
        KPIs: {json.dumps(kpis, indent=2)}
        Trends: {json.dumps(trends, indent=2)}
        
        Focus on key insights, performance indicators, and actionable recommendations.
        """
        
        response = client.chat.completions.create(
            model=settings.azure_openai_deployment,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.7,
        )
        
        return response.choices[0].message.content.strip()
    
    except Exception as e:
        print(f"[Azure OpenAI] Error: {e}")
        return summarize_insights(kpis, trends)


def _bedrock_claude_summary(kpis: Dict[str, Any], trends: Dict[str, Any]) -> str:
    """Generate summary using AWS Bedrock Claude."""
    try:
        import boto3
        client = boto3.client("bedrock-runtime", region_name=settings.aws_region)
        
        prompt = f"""
        Human: Analyze this IT operations data and provide a concise executive summary (<150 words):
        
        KPIs: {json.dumps(kpis, indent=2)}
        Trends: {json.dumps(trends, indent=2)}
        
        Focus on key insights, performance indicators, and actionable recommendations.
        
        Assistant:
        """
        
        response = client.invoke_model(
            modelId=settings.bedrock_model_id,
            body=json.dumps({
                "prompt": prompt,
                "max_tokens_to_sample": 200,
                "temperature": 0.7,
            }),
        )
        
        result = json.loads(response["body"].read())
        return result["completion"].strip()
    
    except Exception as e:
        print(f"[Bedrock Claude] Error: {e}")
        return summarize_insights(kpis, trends)


def generate_insight_summary(context: Dict[str, Any]) -> Dict[str, str]:
    """Generate insights with provider info."""
    kpis = context.get("kpis", {})
    trends = context.get("trends", {})
    
    if settings.llm_provider in ("azure_openai", "bedrock_claude"):
        summary = llm_summary(kpis, trends)
        provider = settings.llm_provider
    else:
        summary = summarize_insights(kpis, trends)
        provider = "rule-based"
    
    return {
        "provider": provider,
        "summary": summary,
    }
