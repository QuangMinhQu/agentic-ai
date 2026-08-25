# Figure and Caption Component Fixture

## Purpose

This fixture tests a source-owned image, visible caption, descriptive alt text, and a paragraph
immediately following the figure. The image path is intentionally relative to this Markdown file.

## Vision Workflow

The following figure depicts a generic computer-vision pipeline: a sensor captures a scene, the
scene becomes an image sample, and a neural network produces predictions. It is a test asset only;
the prose does not claim experimental results.

![A computer-vision workflow with a camera, a landscape image sample, and a neural-network model.](../assets/computer-vision-workflow.png)

*Figure 1. A source-owned computer-vision workflow used to test image placement, size, alt text, and visible caption generation.*

The document builder must preserve the image–caption order. The caption is part of the visible
document, while the image alternative text remains accessibility metadata.
