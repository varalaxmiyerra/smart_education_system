# Smart Education System - CSS Styling Guide

This document provides an overview of the CSS styling architecture for the Smart Education System.

## CSS Files Overview

### 1. `admin.css`
- **Purpose**: Core styles specific to the admin panel
- **Location**: `/static/css/admin.css`
- **Usage**: Automatically included in all admin panel pages

### 2. `global-styles.css`
- **Purpose**: Universal styles applied across all panels (admin, student, trainer)
- **Location**: `/static/css/global-styles.css`
- **Usage**: Automatically included in all base templates
- **Features**:
  - Consistent typography
  - Unified color scheme
  - Enhanced card styles
  - Improved button designs
  - Form element styling
  - Table enhancements
  - Alert and badge styling
  - Navigation improvements
  - Responsive utilities
  - Dark mode support

### 3. `responsive-utils.css`
- **Purpose**: Responsive utility classes for adaptive layouts
- **Location**: `/static/css/responsive-utils.css`
- **Usage**: Automatically included in all base templates
- **Features**:
  - Device-specific visibility classes
  - Responsive spacing utilities
  - Grid system enhancements
  - Mobile-first approach
  - Touch-friendly elements

### 4. `animations.css`
- **Purpose**: Animation and transition effects
- **Location**: `/static/css/animations.css`
- **Usage**: Automatically included in all base templates
- **Features**:
  - Entrance animations (fade, slide, scale)
  - Interactive animations (hover, pulse, bounce)
  - Loading indicators
  - Staggered animations
  - Smooth transitions

### 5. `form-styles.css`
- **Purpose**: Enhanced form element styling
- **Location**: `/static/css/form-styles.css`
- **Usage**: Automatically included in all base templates
- **Features**:
  - Consistent form layouts
  - Enhanced input fields
  - Custom checkboxes and radios
  - File upload styling
  - Form validation feedback
  - Responsive form adjustments

### 6. `dashboard-styles.css`
- **Purpose**: Specialized dashboard styling
- **Location**: `/static/css/dashboard-styles.css`
- **Usage**: Can be included in dashboard templates as needed
- **Features**:
  - Statistics card designs
  - Chart container styling
  - Activity feed layouts
  - Quick action buttons
  - Event scheduling views

### 7. `login-styles.css`
- **Purpose**: Authentication page styling
- **Location**: `/static/css/login-styles.css`
- **Usage**: Can be included in login/registration templates
- **Features**:
  - Modern card-based login forms
  - Social login buttons
  - Responsive authentication layouts
  - Dark mode support for login pages

### 8. `dark-theme.css`
- **Purpose**: Dark mode theme overrides
- **Location**: `/static/css/dark-theme.css`
- **Usage**: Automatically included in all base templates
- **Features**:
  - Dark color scheme for all components
  - Reduced eye strain
  - Theme persistence using localStorage

## Color Palette

- **Primary**: `#089453` (Green)
- **Primary Dark**: `#085c43` (Dark Green)
- **Secondary**: `#2b2c2c` (Dark Gray)
- **Accent**: `#ff6b6b` (Red)
- **Success**: `#28a745` (Green)
- **Warning**: `#ffc107` (Yellow)
- **Danger**: `#dc3545` (Red)
- **Info**: `#17a2b8` (Blue)

## Typography

- **Font Family**: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif
- **Base Size**: 16px
- **Line Height**: 1.6
- **Headings**: 600 weight
- **Body Text**: 400 weight

## Responsive Breakpoints

- **Extra Small**: < 576px
- **Small**: 576px - 767px
- **Medium**: 768px - 991px
- **Large**: 992px - 1199px
- **Extra Large**: ≥ 1200px

## Usage Instructions

1. All CSS files are automatically included through the base templates
2. Additional CSS files can be included in specific templates as needed
3. Custom styles should be added to panel-specific CSS files
4. Utility classes can be used directly in HTML templates

## Best Practices

1. Use semantic class names
2. Leverage utility classes for common patterns
3. Maintain consistency across panels
4. Test responsive designs on all device sizes
5. Ensure accessibility compliance
6. Use CSS variables for maintainable theming

## Maintenance

- Update global styles in `global-styles.css`
- Add panel-specific styles to respective CSS files
- Modify responsive behavior in `responsive-utils.css`
- Update animations in `animations.css`
- Adjust form styles in `form-styles.css`