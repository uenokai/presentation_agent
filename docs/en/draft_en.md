## Slide 1: Introduction to AI Utilization in the Workplace

Here, we would like to introduce the initiatives our headquarters Marketing Division is currently undertaking to leverage AI in internal business operations.

## Slide 2: Introduction

First, I see three main objectives of our current AI utilization efforts. The first is reducing or supplementing work hours and budget. The second is eliminating key-person dependency — reducing tasks that only specific individuals can perform. The third is improving our AI utilization skills, building a foundation for future initiatives. From the next slide onward, I will briefly introduce the specific types of work we are targeting in these efforts.

## Slide 3: Slide Overview

In this presentation, we will introduce the following use cases: "Creating marketing materials for new product launches," "Preparing Q&A for media inquiries and product-related questions," and "Data analysis assistant."

## Slide 4: 1. Creating Marketing Materials for New Product Launches

First, let me discuss creating marketing materials for new product launches. The Marketing Division produces various materials when releasing new products. Among the most representative are Future Highlight — our division-wide marketing strategy documents — press releases officially published for media, and product feature pages on the Nikon official website. Previously, these were created through an iterative process between agencies and our staff, requiring significant effort. We are now using Microsoft M365 Copilot and Copilot Studio to build tools that generate and refine text and documents for these materials through chat-based interactions with AI.

## Slide 5: 1. Creating Marketing Materials for New Product Launches

Let me briefly touch on how the tool is built. The tool is configured with two key elements: a "system prompt" that provides instructions to the AI, and "knowledge" that contains past material samples and expression rules. By setting up these two components, the tool can generate output that aligns with our intent.

## Slide 6: 1. Creating Marketing Materials for New Product Launches

As a specific example, let me introduce how we apply this to the official website's product feature pages. For this tool, we define the following elements in the system prompt and knowledge: the role, output structure, work procedures, expression rules, and output examples. This enables the tool to produce content that largely matches our intentions.

## Slide 7: 1. Creating Marketing Materials for New Product Launches

Here is an image of the output. Following the work procedures set in the system prompt, the process proceeds in two steps. First, in Step 1, the AI generates a structural outline for the feature page, and we finalize the structure through conversation. Then, in Step 2, the AI generates descriptive text for each section, and we again refine the final copy through conversation.

## Slide 8: 2. Preparing Q&A for Media Inquiries and Product Questions

Next, the second initiative. This targets the task of preparing answers to questions from media and users. Previously, staff would manually handle this by referencing past Q&A documents. We are now using Dify, an open-source LLM platform, to build a tool that retrieves and utilizes original text directly from past Q&A documents for reference.

## Slide 9: 2. Preparing Q&A for Media Inquiries and Product Questions

Let me explain how the tool works. Dify allows you to freely design pipelines from user input to output. We use Dify when company policies prevent uploading files to the cloud, or when we need more customized logic. This tool generates high-accuracy answers by repeating a cycle of "information retrieval, evaluation, and re-retrieval" in response to user questions.

## Slide 10: 2. Preparing Q&A for Media Inquiries and Product Questions

Here is an image of the output. The UI is also chat-based — when a user enters a question, related questions and answers from past Q&A documents are output in their original, unmodified form. Staff can then use these original texts as reference to draft the current Q&A response.

## Slide 11: 2. Preparing Q&A for Media Inquiries and Product Questions

Regarding future plans: currently, we are referencing a limited scope of Q&A files. Going forward, we plan to expand the tool to also reference information stored on file-sharing servers. Additionally, if demand is confirmed and approval is granted, we are considering migrating to a cloud environment, taking operational considerations into account.

## Slide 12: 3. Data Analysis Assistant

Finally, the data analysis assistant. The details will be covered in a separate video, but this uses a different cloud environment from the previous two initiatives. We have built a system that allows NIC data aggregation through natural language. Previously, aggregation and verification were done using BI tools, but going forward, it will be possible to request data aggregation from AI using natural language.

## Slide 13: Bonus

That concludes our introduction to the Marketing Division's AI utilization initiatives across three environments. As a bonus — as you may have already noticed — this presentation itself is also generated by AI. The slides, audio, and slide-audio synchronization are all produced through LLMs. We are using Azure OpenAI, utilizing GPT models and a text-to-speech model. That concludes this video.
