# 💡 Configuration Examples

**Real-world examples of how to configure competitor tracking for different types of websites**

## 🎯 SaaS Companies

### Example: Project Management Tools

```yaml
competitors:
  - name: "Asana"
    url: "https://asana.com"
    selectors:
      hero_headline: "h1, .hero-headline"
      main_benefits: ".benefits-section .benefit, .value-props .value-prop"
      pricing: ".pricing-section .plan, .pricing-table .tier"
      key_features: ".features-grid .feature, .product-features li"

  - name: "Monday.com"
    url: "https://monday.com"
    selectors:
      hero_headline: "h1, .hero-title"
      main_benefits: ".benefits .benefit-item"
      pricing: ".pricing-plans .plan"
      key_features: ".features-list .feature"

  - name: "Notion"
    url: "https://notion.so"
    selectors:
      hero_headline: "h1, .notion-semantic-string"
      main_benefits: ".notion-text"
      pricing: ".pricing-tier"
      key_features: ".feature-card"
```

### Example: CRM Software

```yaml
competitors:
  - name: "Salesforce"
    url: "https://salesforce.com"
    selectors:
      hero_headline: "h1, .slds-text-heading_large"
      main_benefits: ".benefits-section p, .value-prop-text"
      pricing: ".pricing-card, .edition-card"
      key_features: ".features-list li, .capability-item"

  - name: "HubSpot"
    url: "https://hubspot.com"
    selectors:
      hero_headline: "h1, .hero-text h1"
      main_benefits: ".benefits .benefit-description"
      pricing: ".pricing-table .pricing-card"
      key_features: ".feature-grid .feature-item"
```

## 🛒 E-commerce Platforms

### Example: E-commerce Solutions

```yaml
competitors:
  - name: "Shopify"
    url: "https://shopify.com"
    selectors:
      hero_headline: "h1, .hero-heading"
      main_benefits: ".benefits-section .benefit, .selling-points li"
      pricing: ".pricing-table .plan, .plan-card"
      key_features: ".features-grid .feature-card"

  - name: "WooCommerce"
    url: "https://woocommerce.com"
    selectors:
      hero_headline: "h1, .page-hero h1"
      main_benefits: ".benefits .benefit-item"
      pricing: ".pricing-section .price-box"
      key_features: ".features-list .feature"

  - name: "BigCommerce"
    url: "https://bigcommerce.com"
    selectors:
      hero_headline: "h1, .hero-title"
      main_benefits: ".value-props .value-prop"
      pricing: ".pricing-plans .plan"
      key_features: ".features .feature-item"
```

## 💰 Fintech Companies

### Example: Payment Processors

```yaml
competitors:
  - name: "Stripe"
    url: "https://stripe.com"
    selectors:
      hero_headline: "h1, .StripeHeader h1"
      main_benefits: ".Benefits .Benefit, .value-prop"
      pricing: ".Pricing .PricingTier"
      key_features: ".FeatureGrid .Feature"

  - name: "Square"
    url: "https://squareup.com"
    selectors:
      hero_headline: "h1, .hero-headline"
      main_benefits: ".benefits-section .benefit"
      pricing: ".pricing-table .plan"
      key_features: ".features-grid .feature"

  - name: "PayPal"
    url: "https://paypal.com/business"
    selectors:
      hero_headline: "h1, .vx_heading"
      main_benefits: ".benefits .benefit-card"
      pricing: ".pricing-section .tier"
      key_features: ".features .feature-item"
```

## 🎨 Design Tools

### Example: Design Software

```yaml
competitors:
  - name: "Figma"
    url: "https://figma.com"
    selectors:
      hero_headline: "h1, .hero-text h1"
      main_benefits: ".benefits-section .benefit"
      pricing: ".pricing-table .plan"
      key_features: ".features-grid .feature"

  - name: "Adobe XD"
    url: "https://adobe.com/products/xd"
    selectors:
      hero_headline: "h1, .spectrum-Heading--sizeXL"
      main_benefits: ".benefits .benefit-item"
      pricing: ".pricing-card"
      key_features: ".feature-list .feature"

  - name: "Sketch"
    url: "https://sketch.com"
    selectors:
      hero_headline: "h1, .hero-title"
      main_benefits: ".features-section .feature"
      pricing: ".pricing-section .plan"
      key_features: ".capabilities .capability"
```

## 📚 Advanced Selector Patterns

### Multiple Fallback Selectors

```yaml
# Try multiple selectors in order - useful when sites change structure
hero_headline: "h1, .hero-title, .main-headline, .page-title, .banner h2"
```

### Specific Section Targeting

```yaml
# Target content within specific sections
main_benefits: ".benefits-section p, .value-props .description, .why-us .reason"
pricing: ".pricing .plan-price, .cost-section .price, .subscription .amount"
```

### Complex Nested Selectors

```yaml
# Target nested elements
key_features: ".features-grid .feature .feature-title, .product-capabilities .capability h3"
pricing: ".pricing-table .tier .price-amount, .plans .plan .cost .number"
```

## 🎯 Industry-Specific Configurations

### Healthcare/Medical

```yaml
competitors:
  - name: "Teladoc"
    url: "https://teladoc.com"
    selectors:
      hero_headline: "h1, .hero-content h1"
      main_benefits: ".benefits .benefit-text, .services .service-description"
      pricing: ".pricing-section .plan, .membership-options .option"
      key_features: ".capabilities .capability, .services-list .service"
```

### Education Technology

```yaml
competitors:
  - name: "Canvas"
    url: "https://instructure.com/canvas"
    selectors:
      hero_headline: "h1, .hero-headline"
      main_benefits: ".benefits .benefit-description"
      pricing: ".pricing-table .edition"
      key_features: ".features-section .feature"
```

### Real Estate

```yaml
competitors:
  - name: "Zillow"
    url: "https://zillow.com/agent-resources"
    selectors:
      hero_headline: "h1, .hero-text h1"
      main_benefits: ".value-props .value-prop"
      pricing: ".pricing-section .plan"
      key_features: ".tools-section .tool"
```

## 🛠 Troubleshooting Selectors

### Common Issues and Solutions

#### Issue: Selector returns empty content

```yaml
# ❌ Too specific
hero_headline: ".homepage-hero .hero-section .hero-content .hero-text h1"

# ✅ More flexible
hero_headline: "h1, .hero-text h1, .hero-content h1"
```

#### Issue: Gets too much content (noise)

```yaml
# ❌ Too broad
main_benefits: "p"

# ✅ More targeted
main_benefits: ".benefits p, .value-props .description, .why-choose-us .reason"
```

#### Issue: Site uses dynamic classes

```yaml
# ❌ Uses generated class names
hero_headline: ".css-1a2b3c4 h1"

# ✅ Uses semantic selectors
hero_headline: "h1, [data-testid='hero-headline'], .hero h1"
```

### Testing Your Selectors

Before adding to config, test in browser console:

```javascript
// Test if selector finds content
document.querySelector("h1")?.textContent

// Test multiple selectors
document.querySelectorAll(".benefits .benefit").forEach(el => console.log(el.textContent))

// Check if content is meaningful
console.log(document.querySelector(".pricing")?.textContent?.includes("$"))
```

## 🎨 Advanced Configuration Options

### Custom Change Thresholds Per Competitor

```yaml
competitors:
  - name: "High-Change Competitor"
    url: "https://example.com"
    selectors:
      hero_headline: "h1"
    # Custom threshold for this competitor
    change_threshold: 0.10  # More sensitive to changes

  - name: "Stable Competitor"
    url: "https://stable.com"
    selectors:
      hero_headline: "h1"
    # Custom threshold for this competitor
    change_threshold: 0.25  # Less sensitive to changes
```

### Tracking Additional Elements

```yaml
competitors:
  - name: "Comprehensive Tracking"
    url: "https://example.com"
    selectors:
      hero_headline: "h1"
      main_benefits: ".benefits .benefit"
      pricing: ".pricing .plan"
      key_features: ".features .feature"
      # Additional elements to track
      testimonials: ".testimonials .testimonial"
      case_studies: ".case-studies .case-study h3"
      blog_titles: ".blog-section .post-title"
      team_size: ".about .team-stats"
      office_locations: ".contact .office"
```

### Schedule Customization

```yaml
# Different schedules for different scenarios
schedule:
  # For highly competitive markets
  day: 1      # First of every month
  hour: 6     # Early morning
  minute: 0

# Or for less competitive markets
schedule:
  day: 15     # Mid-month
  hour: 14    # Afternoon
  minute: 30
```

## 📊 Configuration Best Practices

### 1. Start Simple, Then Expand

```yaml
# Phase 1: Basic tracking
selectors:
  hero_headline: "h1"
  pricing: ".pricing"

# Phase 2: Add more detail
selectors:
  hero_headline: "h1, .hero-title"
  main_benefits: ".benefits .benefit"
  pricing: ".pricing .plan, .price-box"
  key_features: ".features .feature"
```

### 2. Use Descriptive Names

```yaml
competitors:
  - name: "Direct Competitor - Similar Market"
    url: "https://direct-competitor.com"

  - name: "Indirect Competitor - Adjacent Space"
    url: "https://adjacent-competitor.com"

  - name: "Disruptor - New Approach"
    url: "https://disruptor.com"
```

### 3. Group Related Competitors

```yaml
# SaaS Competitors
competitors:
  - name: "Enterprise Competitor A"
    url: "https://enterprise-a.com"

  - name: "Enterprise Competitor B"
    url: "https://enterprise-b.com"

# Then in a separate config or section for SMB competitors
  - name: "SMB Competitor A"
    url: "https://smb-a.com"
```

## 🚀 Ready to Configure?

Use these examples as starting points for your own competitor configurations. Remember:

1. **Start with basic selectors** and test them
2. **Gradually add more specific targeting**
3. **Test each competitor individually** before running full analysis
4. **Monitor logs** to ensure selectors continue working
5. **Update selectors** when competitors redesign their sites

**Next**: Copy one of these examples to your `config.yaml` and customize for your competitors!