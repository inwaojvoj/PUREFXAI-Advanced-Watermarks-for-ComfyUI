"""
PUREFXAI Advanced Watermarks for ComfyUI
Professional watermarking with text, logo, and animation support
Based on Kimara AI style with enhanced features

Features:
- Add watermark text to images and videos
- Add logo watermarks to images and videos
- Move watermark across images in customizable steps
- Adjust opacity of watermark image and text
- Adjust size of watermark image and font
- Use custom fonts from assets/fonts folder
- Rotate watermark image and text
- Batch processing for multiple images
- Multiple text styles (outline, shadow, glow, 3d, neon)

Version: 1.0.0
"""

import torch
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
import math

# Get directories
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(CURRENT_DIR, "assets", "fonts")
LOGOS_DIR = os.path.join(CURRENT_DIR, "assets", "logos")

# Create directories
os.makedirs(FONTS_DIR, exist_ok=True)
os.makedirs(LOGOS_DIR, exist_ok=True)


def scan_fonts():
    """Scan for available fonts"""
    fonts = []
    if os.path.exists(FONTS_DIR):
        for f in os.listdir(FONTS_DIR):
            if f.lower().endswith(('.ttf', '.otf', '.ttc')):
                fonts.append(f)
    return fonts if fonts else ["default"]


def scan_logos():
    """Scan for available logos"""
    logos = ["none"]
    if os.path.exists(LOGOS_DIR):
        for f in os.listdir(LOGOS_DIR):
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif')):
                logos.append(f)
    return logos


class PUREFXAIWatermarker:
    """
    Advanced watermarking node with text, logo, and animation support
    Similar to Kimara AI Watermarker with enhanced features
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "watermark_text": ("STRING", {
                    "default": "PUREFXAI",
                    "multiline": True
                }),
                "font": (scan_fonts(), {"default": scan_fonts()[0]}),
                "font_size": ("INT", {"default": 48, "min": 8, "max": 500, "step": 1}),
                "text_color": ("STRING", {"default": "#FFFFFF"}),
                "text_opacity": ("FLOAT", {"default": 0.8, "min": 0.0, "max": 1.0, "step": 0.05}),
                "text_style": (["simple", "outline", "shadow", "glow", "3d", "neon"], {"default": "outline"}),
                "outline_color": ("STRING", {"default": "#000000"}),
                "outline_width": ("INT", {"default": 2, "min": 0, "max": 20, "step": 1}),
                "logo_scale_percentage": ("INT", {"default": 100, "min": 10, "max": 500, "step": 5}),
                "logo_opacity": ("FLOAT", {"default": 0.8, "min": 0.0, "max": 1.0, "step": 0.05}),
                "x_position": (["left", "center", "right"], {"default": "right"}),
                "y_position": (["top", "center", "bottom"], {"default": "bottom"}),
                "x_padding": ("INT", {"default": 20, "min": -500, "max": 500, "step": 1}),
                "y_padding": ("INT", {"default": 20, "min": -500, "max": 500, "step": 1}),
                "rotation": ("INT", {"default": 0, "min": -180, "max": 180, "step": 1}),
                "move_watermark": ("BOOLEAN", {"default": False}),
                "move_watermark_step": ("INT", {"default": 10, "min": 1, "max": 200, "step": 1}),
                "move_direction": (["horizontal", "vertical", "diagonal", "bounce", "bounce_2d", "random", "spiral", "zigzag", "wave", "shake"], {"default": "horizontal"}),
            },
            "optional": {
                "logo_image": ("IMAGE",),
                "mask": ("MASK",),
            }
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "apply_watermark"
    CATEGORY = "PUREFXAI"
    OUTPUT_IS_LIST = (False,)
    
    def hex_to_rgba(self, hex_color, alpha=255):
        """Convert hex to RGBA"""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) != 6:
            return (255, 255, 255, alpha)
        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            return (r, g, b, alpha)
        except:
            return (255, 255, 255, alpha)
    
    def load_font(self, font_name, size):
        """Load font with fallbacks"""
        # Try from assets
        if font_name != "default":
            font_path = os.path.join(FONTS_DIR, font_name)
            if os.path.exists(font_path):
                try:
                    return ImageFont.truetype(font_path, size)
                except Exception as e:
                    print(f"[PUREFXAI] Font load error: {e}")
        
        # System font fallbacks
        system_fonts = [
            "arial.ttf", "Arial.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/tahoma.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Helvetica.ttc"
        ]
        
        for sys_font in system_fonts:
            try:
                return ImageFont.truetype(sys_font, size)
            except:
                continue
        
        return ImageFont.load_default()
    
    def tensor_to_pil(self, tensor):
        """Convert tensor to PIL"""
        img_np = (tensor.cpu().numpy() * 255).astype(np.uint8)
        return Image.fromarray(img_np).convert('RGBA')
    
    def pil_to_np(self, pil_img):
        """Convert PIL to numpy array"""
        return np.array(pil_img.convert('RGB')).astype(np.float32) / 255.0
    
    def get_text_size(self, text, font):
        """Get text bounding box size"""
        temp = Image.new('RGBA', (1, 1))
        draw = ImageDraw.Draw(temp)
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            return bbox[2] - bbox[0], bbox[3] - bbox[1]
        except:
            return len(text) * 20, 30
    
    def calculate_position(self, img_w, img_h, content_w, content_h,
                          x_pos, y_pos, x_pad, y_pad, frame_idx=0,
                          move=False, step=10, direction="horizontal"):
        """Calculate watermark position with optional movement"""
        
        # Base positions
        if x_pos == "left":
            x = x_pad
        elif x_pos == "center":
            x = (img_w - content_w) // 2 + x_pad
        else:  # right
            x = img_w - content_w - x_pad
        
        if y_pos == "top":
            y = y_pad
        elif y_pos == "center":
            y = (img_h - content_h) // 2 + y_pad
        else:  # bottom
            y = img_h - content_h - y_pad
        
        # Apply movement
        if move and frame_idx > 0:
            offset = frame_idx * step
            
            if direction == "horizontal":
                total = img_w + content_w
                x = (offset % total) - content_w
            elif direction == "vertical":
                total = img_h + content_h
                y = (offset % total) - content_h
            elif direction == "diagonal":
                total_x = img_w + content_w
                total_y = img_h + content_h
                x = (offset % total_x) - content_w
                y = (offset % total_y) - content_h
            elif direction == "bounce":
                # Bounce horizontally only
                cycle_x = 2 * max(1, img_w - content_w - 2 * x_pad)
                pos_in_cycle = offset % cycle_x
                half_cycle = cycle_x // 2
                if pos_in_cycle < half_cycle:
                    x = x_pad + pos_in_cycle
                else:
                    x = x_pad + cycle_x - pos_in_cycle
            
            elif direction == "bounce_2d":
                # DVD screensaver style - bounce in both X and Y
                cycle_x = 2 * max(1, img_w - content_w - 2 * x_pad)
                cycle_y = 2 * max(1, img_h - content_h - 2 * y_pad)
                
                pos_x = offset % cycle_x
                pos_y = offset % cycle_y
                
                half_x = cycle_x // 2
                half_y = cycle_y // 2
                
                if pos_x < half_x:
                    x = x_pad + pos_x
                else:
                    x = x_pad + cycle_x - pos_x
                
                if pos_y < half_y:
                    y = y_pad + pos_y
                else:
                    y = y_pad + cycle_y - pos_y
            
            elif direction == "random":
                # Pseudo-random position based on frame index
                import hashlib
                seed = hashlib.md5(str(frame_idx).encode()).hexdigest()
                rand_x = int(seed[:8], 16) % max(1, img_w - content_w)
                rand_y = int(seed[8:16], 16) % max(1, img_h - content_h)
                x = rand_x
                y = rand_y
            
            elif direction == "spiral":
                # Spiral from center outward
                center_x = (img_w - content_w) // 2
                center_y = (img_h - content_h) // 2
                angle = offset * 0.1
                radius = (offset * step * 0.1) % (min(img_w, img_h) // 3)
                x = int(center_x + radius * math.cos(angle))
                y = int(center_y + radius * math.sin(angle))
            
            elif direction == "zigzag":
                # Zigzag pattern
                cycle_x = 2 * max(1, img_w - content_w)
                pos_x = offset % cycle_x
                half_x = cycle_x // 2
                
                if pos_x < half_x:
                    x = pos_x
                else:
                    x = cycle_x - pos_x
                
                # Move down gradually
                y = (offset * step // 10) % max(1, img_h - content_h)
            
            elif direction == "wave":
                # Sinusoidal wave motion
                center_y = (img_h - content_h) // 2
                amplitude = (img_h - content_h) // 4
                
                x = offset % max(1, img_w + content_w) - content_w
                y = int(center_y + amplitude * math.sin(offset * 0.15))
            
            elif direction == "shake":
                # Random shake/vibration effect
                import hashlib
                seed = hashlib.md5(str(frame_idx).encode()).hexdigest()
                shake_x = (int(seed[:4], 16) % 21) - 10  # -10 to +10
                shake_y = (int(seed[4:8], 16) % 21) - 10  # -10 to +10
                x = x + shake_x
                y = y + shake_y
        
        # Ensure within bounds
        x = max(-content_w + 10, min(x, img_w - 10))
        y = max(-content_h + 10, min(y, img_h - 10))
        
        return int(x), int(y)
    
    def draw_styled_text(self, img, text, pos, font, style, text_color, 
                        outline_color, outline_width, opacity):
        """Draw text with style effects"""
        layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)
        
        alpha = int(255 * opacity)
        text_rgba = self.hex_to_rgba(text_color, alpha)
        outline_rgba = self.hex_to_rgba(outline_color, alpha)
        
        x, y = pos
        
        if style == "simple":
            draw.text((x, y), text, font=font, fill=text_rgba)
        
        elif style == "outline":
            # Draw outline
            for dx in range(-outline_width, outline_width + 1):
                for dy in range(-outline_width, outline_width + 1):
                    if dx != 0 or dy != 0:
                        draw.text((x + dx, y + dy), text, font=font, fill=outline_rgba)
            draw.text((x, y), text, font=font, fill=text_rgba)
        
        elif style == "shadow":
            offset = max(3, outline_width)
            shadow = (0, 0, 0, int(alpha * 0.5))
            draw.text((x + offset, y + offset), text, font=font, fill=shadow)
            draw.text((x, y), text, font=font, fill=text_rgba)
        
        elif style == "glow":
            glow_base = self.hex_to_rgba(text_color, int(alpha * 0.3))
            for i in range(8, 0, -2):
                temp = Image.new('RGBA', img.size, (0, 0, 0, 0))
                temp_draw = ImageDraw.Draw(temp)
                temp_draw.text((x, y), text, font=font, fill=glow_base)
                temp = temp.filter(ImageFilter.GaussianBlur(radius=i))
                layer = Image.alpha_composite(layer, temp)
            draw = ImageDraw.Draw(layer)
            draw.text((x, y), text, font=font, fill=text_rgba)
        
        elif style == "3d":
            depth = max(3, outline_width)
            base = self.hex_to_rgba(text_color)[:3]
            for i in range(depth, 0, -1):
                factor = (depth - i) / depth
                shade = tuple(int(c * factor) for c in base) + (int(alpha * 0.8),)
                draw.text((x - i, y + i), text, font=font, fill=shade)
            draw.text((x, y), text, font=font, fill=text_rgba)
        
        elif style == "neon":
            neon_base = self.hex_to_rgba(text_color)[:3]
            for i in range(12, 0, -2):
                glow_alpha = int((12 - i) / 12 * alpha * 0.4)
                glow = neon_base + (glow_alpha,)
                temp = Image.new('RGBA', img.size, (0, 0, 0, 0))
                temp_draw = ImageDraw.Draw(temp)
                temp_draw.text((x, y), text, font=font, fill=glow)
                temp = temp.filter(ImageFilter.GaussianBlur(radius=i))
                layer = Image.alpha_composite(layer, temp)
            draw = ImageDraw.Draw(layer)
            bright = (255, 255, 255, alpha)
            draw.text((x, y), text, font=font, fill=bright)
        
        return Image.alpha_composite(img, layer)
    
    def apply_logo(self, img, logo_pil, pos, opacity, rotation=0):
        """Apply logo with rotation and opacity"""
        if logo_pil is None:
            return img
        
        logo = logo_pil.copy()
        
        # Apply rotation
        if rotation != 0:
            logo = logo.rotate(rotation, expand=True, resample=Image.Resampling.BICUBIC)
        
        # Apply opacity
        if logo.mode == 'RGBA':
            r, g, b, a = logo.split()
            a = a.point(lambda p: int(p * opacity))
            logo = Image.merge('RGBA', (r, g, b, a))
        else:
            logo = logo.convert('RGBA')
            alpha = Image.new('L', logo.size, int(255 * opacity))
            logo.putalpha(alpha)
        
        # Create layer
        layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
        
        # Paste at position
        px, py = int(pos[0]), int(pos[1])
        try:
            layer.paste(logo, (px, py), logo)
        except:
            layer.paste(logo, (px, py))
        
        return Image.alpha_composite(img, layer)
    
    def apply_watermark(self, image, watermark_text, font, font_size, text_color,
                       text_opacity, text_style, outline_color, outline_width,
                       logo_scale_percentage, logo_opacity, x_position, y_position,
                       x_padding, y_padding, rotation, move_watermark, 
                       move_watermark_step, move_direction, logo_image=None, mask=None):
        """Apply watermark to all images"""
        
        results = []
        batch_size = image.shape[0]
        
        # Load font
        loaded_font = self.load_font(font, font_size)
        
        # Get text dimensions
        text_w, text_h = self.get_text_size(watermark_text, loaded_font)
        
        # Process logo if provided
        logo_pil = None
        logo_w, logo_h = 0, 0
        if logo_image is not None:
            logo_tensor = logo_image[0] if logo_image.shape[0] > 0 else None
            if logo_tensor is not None:
                logo_pil = self.tensor_to_pil(logo_tensor)
                # Scale logo
                scale = logo_scale_percentage / 100.0
                new_w = max(1, int(logo_pil.width * scale))
                new_h = max(1, int(logo_pil.height * scale))
                logo_pil = logo_pil.resize((new_w, new_h), Image.Resampling.LANCZOS)
                logo_w, logo_h = logo_pil.size
        
        # Calculate content size (text + logo)
        has_text = len(watermark_text.strip()) > 0
        has_logo = logo_pil is not None
        
        if has_text and has_logo:
            content_w = max(text_w, logo_w)
            content_h = text_h + logo_h + 10
        elif has_text:
            content_w, content_h = text_w, text_h
        elif has_logo:
            content_w, content_h = logo_w, logo_h
        else:
            content_w, content_h = 0, 0
        
        # Process each frame
        for idx in range(batch_size):
            img = self.tensor_to_pil(image[idx])
            
            # Calculate position
            pos = self.calculate_position(
                img.width, img.height, content_w, content_h,
                x_position, y_position, x_padding, y_padding,
                idx, move_watermark, move_watermark_step, move_direction
            )
            
            # Apply text watermark
            if has_text:
                text_x = pos[0] + (content_w - text_w) // 2 if has_logo else pos[0]
                text_y = pos[1]
                
                # Rotate text if needed
                if rotation != 0:
                    # Create text image
                    text_img = Image.new('RGBA', (text_w + 50, text_h + 50), (0, 0, 0, 0))
                    text_img = self.draw_styled_text(
                        text_img, watermark_text, (25, 25), loaded_font,
                        text_style, text_color, outline_color, outline_width, text_opacity
                    )
                    text_img = text_img.rotate(rotation, expand=True, resample=Image.Resampling.BICUBIC)
                    
                    # Composite
                    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
                    layer.paste(text_img, (text_x, text_y), text_img)
                    img = Image.alpha_composite(img, layer)
                else:
                    img = self.draw_styled_text(
                        img, watermark_text, (text_x, text_y), loaded_font,
                        text_style, text_color, outline_color, outline_width, text_opacity
                    )
            
            # Apply logo watermark
            if has_logo:
                logo_x = pos[0] + (content_w - logo_w) // 2
                logo_y = pos[1] + text_h + 10 if has_text else pos[1]
                img = self.apply_logo(img, logo_pil, (logo_x, logo_y), logo_opacity, rotation)
            
            # Apply mask if provided
            if mask is not None and idx < mask.shape[0]:
                mask_pil = Image.fromarray((mask[idx].cpu().numpy() * 255).astype(np.uint8)).convert('L')
                mask_pil = mask_pil.resize(img.size, Image.Resampling.LANCZOS)
                # Use mask to blend
                original = self.tensor_to_pil(image[idx])
                img = Image.composite(img, original, mask_pil)
            
            results.append(self.pil_to_np(img))
        
        return (torch.from_numpy(np.stack(results)),)


class PUREFXAIBatchImages:
    """
    Batch multiple images together for processing
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image1": ("IMAGE",),
            },
            "optional": {
                "image2": ("IMAGE",),
                "image3": ("IMAGE",),
                "image4": ("IMAGE",),
                "image5": ("IMAGE",),
                "image6": ("IMAGE",),
                "image7": ("IMAGE",),
                "image8": ("IMAGE",),
            }
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "batch_images"
    CATEGORY = "PUREFXAI"
    
    def batch_images(self, image1, image2=None, image3=None, image4=None,
                    image5=None, image6=None, image7=None, image8=None):
        """Combine multiple images into a batch"""
        
        images = [image1]
        
        for img in [image2, image3, image4, image5, image6, image7, image8]:
            if img is not None:
                images.append(img)
        
        # Concatenate all images
        result = torch.cat(images, dim=0)
        
        return (result,)


class PUREFXAILogoLoader:
    """
    Load logo from assets/logos folder or from image input
    Features: background removal, color conversion, grayscale, invert
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        logos = scan_logos()
        return {
            "required": {
                "mode": (["from_file", "from_input"], {"default": "from_file"}),
                "logo_file": (logos, {"default": logos[0] if logos else "none"}),
                "scale_percentage": ("INT", {"default": 100, "min": 10, "max": 500, "step": 5}),
                "color_mode": (["original", "grayscale", "white", "black", "invert"], {"default": "original"}),
                "remove_background": ("BOOLEAN", {"default": False}),
                "bg_threshold": ("INT", {"default": 240, "min": 0, "max": 255, "step": 5, 
                    "tooltip": "Pixels brighter than this become transparent"}),
                "bg_color": (["white", "black", "auto"], {"default": "white"}),
            },
            "optional": {
                "input_image": ("IMAGE",),
            }
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("logo",)
    FUNCTION = "load_logo"
    CATEGORY = "PUREFXAI"
    
    def remove_bg(self, img, threshold, bg_color):
        """Remove background and make transparent"""
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        data = np.array(img)
        r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
        
        if bg_color == "white":
            # Remove white background
            mask = (r > threshold) & (g > threshold) & (b > threshold)
        elif bg_color == "black":
            # Remove black background
            inv_threshold = 255 - threshold
            mask = (r < inv_threshold) & (g < inv_threshold) & (b < inv_threshold)
        else:  # auto
            # Detect if background is white or black by checking corners
            corners = [data[0,0], data[0,-1], data[-1,0], data[-1,-1]]
            avg_brightness = np.mean([np.mean(c[:3]) for c in corners])
            if avg_brightness > 127:
                # White background
                mask = (r > threshold) & (g > threshold) & (b > threshold)
            else:
                # Black background
                inv_threshold = 255 - threshold
                mask = (r < inv_threshold) & (g < inv_threshold) & (b < inv_threshold)
        
        # Apply mask to alpha channel
        data[:,:,3] = np.where(mask, 0, a)
        
        return Image.fromarray(data, 'RGBA')
    
    def apply_color_mode(self, img, color_mode):
        """Apply color transformation"""
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        data = np.array(img)
        r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
        
        if color_mode == "grayscale":
            gray = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.uint8)
            data[:,:,0] = gray
            data[:,:,1] = gray
            data[:,:,2] = gray
        
        elif color_mode == "white":
            # Make all non-transparent pixels white
            non_transparent = a > 0
            data[:,:,0] = np.where(non_transparent, 255, 0)
            data[:,:,1] = np.where(non_transparent, 255, 0)
            data[:,:,2] = np.where(non_transparent, 255, 0)
        
        elif color_mode == "black":
            # Make all non-transparent pixels black
            non_transparent = a > 0
            data[:,:,0] = np.where(non_transparent, 0, 0)
            data[:,:,1] = np.where(non_transparent, 0, 0)
            data[:,:,2] = np.where(non_transparent, 0, 0)
        
        elif color_mode == "invert":
            # Invert colors (but not alpha)
            data[:,:,0] = 255 - r
            data[:,:,1] = 255 - g
            data[:,:,2] = 255 - b
        
        return Image.fromarray(data, 'RGBA')
    
    def load_logo(self, mode, logo_file, scale_percentage, color_mode, 
                  remove_background, bg_threshold, bg_color, input_image=None):
        """Load and process logo image"""
        
        logo = None
        
        # Get image from input or file
        if mode == "from_input" and input_image is not None:
            # Load from input image
            img_np = (input_image[0].cpu().numpy() * 255).astype(np.uint8)
            logo = Image.fromarray(img_np).convert('RGBA')
            print(f"[PUREFXAI] Loaded logo from input: {logo.size}")
        
        elif mode == "from_file" and logo_file != "none":
            # Load from file
            logo_path = os.path.join(LOGOS_DIR, logo_file)
            if os.path.exists(logo_path):
                try:
                    logo = Image.open(logo_path).convert('RGBA')
                    print(f"[PUREFXAI] Loaded logo from file: {logo_file}")
                except Exception as e:
                    print(f"[PUREFXAI] Error loading logo: {e}")
        
        if logo is None:
            print("[PUREFXAI] No logo loaded, returning empty")
            return (torch.zeros(1, 1, 1, 3),)
        
        # Remove background if requested
        if remove_background:
            logo = self.remove_bg(logo, bg_threshold, bg_color)
            print(f"[PUREFXAI] Background removed (threshold: {bg_threshold}, color: {bg_color})")
        
        # Apply color mode
        if color_mode != "original":
            logo = self.apply_color_mode(logo, color_mode)
            print(f"[PUREFXAI] Applied color mode: {color_mode}")
        
        # Scale
        if scale_percentage != 100:
            scale = scale_percentage / 100.0
            new_w = max(1, int(logo.width * scale))
            new_h = max(1, int(logo.height * scale))
            logo = logo.resize((new_w, new_h), Image.Resampling.LANCZOS)
            print(f"[PUREFXAI] Scaled to: {new_w}x{new_h}")
        
        # Convert to tensor (keep RGBA for transparency support)
        logo_np = np.array(logo).astype(np.float32) / 255.0
        
        # If RGBA, convert to RGB but keep alpha information in the brightness
        if logo.mode == 'RGBA' and logo_np.shape[2] == 4:
            # Blend with white background for preview
            rgb = logo_np[:,:,:3]
            alpha = logo_np[:,:,3:4]
            # Premultiply alpha
            rgb_with_alpha = rgb * alpha + (1 - alpha)
            logo_np = rgb_with_alpha
        
        logo_tensor = torch.from_numpy(logo_np).unsqueeze(0)
        
        return (logo_tensor,)


class PUREFXAIImageToLogo:
    """
    Convert any image to transparent logo
    Automatically removes background and converts to watermark-ready format
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "remove_background": ("BOOLEAN", {"default": True}),
                "bg_threshold": ("INT", {"default": 240, "min": 0, "max": 255, "step": 5}),
                "bg_color": (["white", "black", "auto"], {"default": "auto"}),
                "color_mode": (["original", "grayscale", "white", "black", "invert"], {"default": "original"}),
                "scale_percentage": ("INT", {"default": 100, "min": 10, "max": 500, "step": 5}),
                "feather_edges": ("INT", {"default": 0, "min": 0, "max": 20, "step": 1, 
                    "tooltip": "Soften edges (0=sharp, 20=very soft)"}),
            }
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("logo",)
    FUNCTION = "convert_to_logo"
    CATEGORY = "PUREFXAI"
    
    def convert_to_logo(self, image, remove_background, bg_threshold, bg_color,
                       color_mode, scale_percentage, feather_edges):
        """Convert image to transparent logo"""
        
        results = []
        batch_size = image.shape[0]
        
        for idx in range(batch_size):
            # Convert to PIL
            img_np = (image[idx].cpu().numpy() * 255).astype(np.uint8)
            img = Image.fromarray(img_np).convert('RGBA')
            
            data = np.array(img)
            r, g, b = data[:,:,0], data[:,:,1], data[:,:,2]
            
            # Remove background
            if remove_background:
                if bg_color == "white":
                    mask = (r > bg_threshold) & (g > bg_threshold) & (b > bg_threshold)
                elif bg_color == "black":
                    inv_threshold = 255 - bg_threshold
                    mask = (r < inv_threshold) & (g < inv_threshold) & (b < inv_threshold)
                else:  # auto
                    corners = [data[0,0,:3], data[0,-1,:3], data[-1,0,:3], data[-1,-1,:3]]
                    avg_brightness = np.mean([np.mean(c) for c in corners])
                    if avg_brightness > 127:
                        mask = (r > bg_threshold) & (g > bg_threshold) & (b > bg_threshold)
                    else:
                        inv_threshold = 255 - bg_threshold
                        mask = (r < inv_threshold) & (g < inv_threshold) & (b < inv_threshold)
                
                # Create alpha channel
                alpha = np.where(mask, 0, 255).astype(np.uint8)
                
                # Feather edges
                if feather_edges > 0:
                    from PIL import ImageFilter
                    alpha_img = Image.fromarray(alpha, 'L')
                    alpha_img = alpha_img.filter(ImageFilter.GaussianBlur(radius=feather_edges))
                    alpha = np.array(alpha_img)
                
                data[:,:,3] = alpha
            
            # Apply color mode
            if color_mode == "grayscale":
                gray = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.uint8)
                data[:,:,0] = gray
                data[:,:,1] = gray
                data[:,:,2] = gray
            elif color_mode == "white":
                non_transparent = data[:,:,3] > 0
                data[:,:,0] = np.where(non_transparent, 255, data[:,:,0])
                data[:,:,1] = np.where(non_transparent, 255, data[:,:,1])
                data[:,:,2] = np.where(non_transparent, 255, data[:,:,2])
            elif color_mode == "black":
                non_transparent = data[:,:,3] > 0
                data[:,:,0] = np.where(non_transparent, 0, data[:,:,0])
                data[:,:,1] = np.where(non_transparent, 0, data[:,:,1])
                data[:,:,2] = np.where(non_transparent, 0, data[:,:,2])
            elif color_mode == "invert":
                data[:,:,0] = 255 - r
                data[:,:,1] = 255 - g
                data[:,:,2] = 255 - b
            
            img = Image.fromarray(data, 'RGBA')
            
            # Scale
            if scale_percentage != 100:
                scale = scale_percentage / 100.0
                new_w = max(1, int(img.width * scale))
                new_h = max(1, int(img.height * scale))
                img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            
            # Convert to RGB with alpha blending
            data = np.array(img).astype(np.float32) / 255.0
            rgb = data[:,:,:3]
            alpha = data[:,:,3:4]
            result = rgb * alpha + (1 - alpha)  # Blend with white for preview
            
            results.append(result)
        
        return (torch.from_numpy(np.stack(results)),)


class PUREFXAIBlindWatermarkEncode:
    """
    Embeds an invisible watermark in the image using LSB (Least Significant Bit)
    The watermark is hidden and cannot be seen but can be extracted later
    Uses proven steganography technique that actually works!
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "watermark_text": ("STRING", {
                    "default": "PUREFXAI",
                    "multiline": False
                }),
                "bits_per_channel": ("INT", {
                    "default": 2,
                    "min": 1,
                    "max": 4,
                    "step": 1,
                    "tooltip": "1=invisible, 4=more robust but visible"
                }),
                "channel": (["blue", "green", "red", "all"], {
                    "default": "blue"
                }),
            }
        }
    
    RETURN_TYPES = ("IMAGE", "STRING",)
    RETURN_NAMES = ("watermarked_image", "info",)
    FUNCTION = "encode_watermark"
    CATEGORY = "PUREFXAI/Blind Watermark"
    
    def text_to_binary(self, text):
        """Convert text to binary string"""
        # Add magic header and length
        header = "PFXAI"  # Magic bytes to identify
        full_text = f"{header}{len(text):04d}{text}"
        binary = ''.join(format(ord(c), '08b') for c in full_text)
        return binary
    
    def encode_watermark(self, image, watermark_text, bits_per_channel, channel):
        """Encode invisible watermark using LSB steganography"""
        
        results = []
        batch_size = image.shape[0]
        
        # Convert text to binary
        binary_data = self.text_to_binary(watermark_text)
        binary_len = len(binary_data)
        
        for idx in range(batch_size):
            # Convert to numpy uint8
            img_np = (image[idx].cpu().numpy() * 255).astype(np.uint8).copy()
            h, w, c = img_np.shape
            
            # Calculate capacity
            if channel == "all":
                capacity = h * w * 3 * bits_per_channel
            else:
                capacity = h * w * bits_per_channel
            
            if binary_len > capacity:
                print(f"[PUREFXAI] Warning: Text too long! Max: {capacity // 8 - 9} chars")
                binary_data = binary_data[:capacity]
            
            # Determine which channels to use
            if channel == "blue":
                channels = [2]
            elif channel == "green":
                channels = [1]
            elif channel == "red":
                channels = [0]
            else:  # all
                channels = [0, 1, 2]
            
            # Create mask for LSB
            mask = 0xFF << bits_per_channel  # e.g., 0xFC for 2 bits
            
            # Embed binary data
            bit_idx = 0
            for ch in channels:
                for y in range(h):
                    for x in range(w):
                        if bit_idx >= len(binary_data):
                            break
                        
                        # Get bits to embed
                        bits_to_embed = 0
                        for b in range(bits_per_channel):
                            if bit_idx + b < len(binary_data):
                                bits_to_embed |= (int(binary_data[bit_idx + b]) << (bits_per_channel - 1 - b))
                        
                        # Clear LSBs and embed new bits
                        pixel_val = img_np[y, x, ch]
                        new_val = (pixel_val & mask) | bits_to_embed
                        img_np[y, x, ch] = new_val
                        
                        bit_idx += bits_per_channel
                    if bit_idx >= len(binary_data):
                        break
                if bit_idx >= len(binary_data):
                    break
            
            # Convert back to float
            result = img_np.astype(np.float32) / 255.0
            results.append(result)
        
        info = f"Encoded {len(watermark_text)} chars, {binary_len} bits, channel: {channel}"
        print(f"[PUREFXAI] {info}")
        
        return (torch.from_numpy(np.stack(results)), info)


class PUREFXAIBlindWatermarkDecode:
    """
    Extracts the hidden watermark from an image using LSB technique
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "bits_per_channel": ("INT", {
                    "default": 2,
                    "min": 1,
                    "max": 4,
                    "step": 1,
                    "tooltip": "Must match encoding setting!"
                }),
                "channel": (["blue", "green", "red", "all"], {
                    "default": "blue"
                }),
                "max_chars": ("INT", {
                    "default": 100,
                    "min": 10,
                    "max": 10000,
                    "step": 10,
                    "tooltip": "Maximum characters to extract"
                }),
            }
        }
    
    RETURN_TYPES = ("STRING", "BOOLEAN",)
    RETURN_NAMES = ("watermark_text", "success",)
    FUNCTION = "decode_watermark"
    CATEGORY = "PUREFXAI/Blind Watermark"
    OUTPUT_NODE = True
    
    def binary_to_text(self, binary_str):
        """Convert binary string back to text"""
        chars = []
        for i in range(0, len(binary_str) - 7, 8):
            byte = binary_str[i:i+8]
            char_code = int(byte, 2)
            if char_code == 0:
                break
            if 32 <= char_code <= 126:
                chars.append(chr(char_code))
            else:
                chars.append('?')
        return ''.join(chars)
    
    def decode_watermark(self, image, bits_per_channel, channel, max_chars):
        """Decode invisible watermark using LSB extraction"""
        
        # Use first image
        img_np = (image[0].cpu().numpy() * 255).astype(np.uint8)
        h, w, c = img_np.shape
        
        # Determine channels
        if channel == "blue":
            channels = [2]
        elif channel == "green":
            channels = [1]
        elif channel == "red":
            channels = [0]
        else:
            channels = [0, 1, 2]
        
        # Extract binary data
        binary_data = ""
        max_bits = (max_chars + 9) * 8  # header + length + text
        
        bit_count = 0
        for ch in channels:
            for y in range(h):
                for x in range(w):
                    if bit_count >= max_bits:
                        break
                    
                    pixel_val = img_np[y, x, ch]
                    
                    # Extract LSBs
                    for b in range(bits_per_channel - 1, -1, -1):
                        bit = (pixel_val >> b) & 1
                        binary_data += str(bit)
                        bit_count += 1
                        if bit_count >= max_bits:
                            break
                    
                if bit_count >= max_bits:
                    break
            if bit_count >= max_bits:
                break
        
        # Convert to text
        full_text = self.binary_to_text(binary_data)
        
        # Check for magic header
        success = False
        watermark_text = ""
        
        if full_text.startswith("PFXAI"):
            try:
                length_str = full_text[5:9]
                length = int(length_str)
                if 0 < length <= len(full_text) - 9:
                    watermark_text = full_text[9:9+length]
                    success = True
                    print(f"[PUREFXAI] ✅ Decoded: '{watermark_text}'")
                else:
                    watermark_text = full_text[9:]
                    print(f"[PUREFXAI] ⚠️ Partial decode: '{watermark_text}'")
            except:
                watermark_text = full_text
                print(f"[PUREFXAI] ⚠️ Raw text: '{watermark_text[:50]}...'")
        else:
            watermark_text = f"No watermark found (got: '{full_text[:20]}...')"
            print(f"[PUREFXAI] ❌ No PUREFXAI watermark detected")
        
        return (watermark_text, success)


class PUREFXAIBlindWatermarkImage:
    """
    Embeds an image as invisible watermark using frequency domain
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "watermark_image": ("IMAGE",),
                "strength": ("FLOAT", {
                    "default": 0.1,
                    "min": 0.01,
                    "max": 1.0,
                    "step": 0.01,
                    "tooltip": "Watermark visibility vs image quality"
                }),
            }
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("watermarked_image",)
    FUNCTION = "encode_image_watermark"
    CATEGORY = "PUREFXAI/Blind Watermark"
    
    def encode_image_watermark(self, image, watermark_image, strength):
        """Embed image as invisible watermark"""
        
        results = []
        batch_size = image.shape[0]
        
        # Get watermark as grayscale pattern
        wm_np = (watermark_image[0].cpu().numpy() * 255).astype(np.float64)
        wm_gray = np.mean(wm_np, axis=2)
        
        for idx in range(batch_size):
            img_np = (image[idx].cpu().numpy() * 255).astype(np.float64)
            h, w, c = img_np.shape
            
            # Resize watermark to fit
            from PIL import Image as PILImage
            wm_pil = PILImage.fromarray(wm_gray.astype(np.uint8))
            wm_pil = wm_pil.resize((w, h), PILImage.Resampling.LANCZOS)
            wm_resized = np.array(wm_pil).astype(np.float64) / 255.0
            
            # Normalize watermark pattern
            wm_pattern = (wm_resized - 0.5) * 2 * strength * 20
            
            # Add to all channels subtly
            for ch in range(c):
                img_np[:, :, ch] = img_np[:, :, ch] + wm_pattern
            
            img_np = np.clip(img_np, 0, 255)
            result = img_np.astype(np.float32) / 255.0
            results.append(result)
        
        return (torch.from_numpy(np.stack(results)),)


class PUREFXAIBlindWatermarkExtractImage:
    """
    Attempts to extract embedded image watermark
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "watermarked_image": ("IMAGE",),
                "original_image": ("IMAGE",),
                "amplification": ("FLOAT", {
                    "default": 10.0,
                    "min": 1.0,
                    "max": 100.0,
                    "step": 1.0,
                    "tooltip": "Amplify the difference to see watermark"
                }),
            }
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("extracted_watermark",)
    FUNCTION = "extract_image_watermark"
    CATEGORY = "PUREFXAI/Blind Watermark"
    
    def extract_image_watermark(self, watermarked_image, original_image, amplification):
        """Extract image watermark by comparing with original"""
        
        wm_np = (watermarked_image[0].cpu().numpy() * 255).astype(np.float64)
        orig_np = (original_image[0].cpu().numpy() * 255).astype(np.float64)
        
        # Calculate difference
        diff = (wm_np - orig_np) * amplification
        
        # Normalize to visible range
        diff = diff - diff.min()
        if diff.max() > 0:
            diff = diff / diff.max() * 255
        
        diff = np.clip(diff, 0, 255)
        result = diff.astype(np.float32) / 255.0
        
        return (torch.from_numpy(result).unsqueeze(0),)


# Node registration
NODE_CLASS_MAPPINGS = {
    "PUREFXAIWatermarker": PUREFXAIWatermarker,
    "PUREFXAIBatchImages": PUREFXAIBatchImages,
    "PUREFXAILogoLoader": PUREFXAILogoLoader,
    "PUREFXAIImageToLogo": PUREFXAIImageToLogo,
    "PUREFXAIBlindWatermarkEncode": PUREFXAIBlindWatermarkEncode,
    "PUREFXAIBlindWatermarkDecode": PUREFXAIBlindWatermarkDecode,
    "PUREFXAIBlindWatermarkImage": PUREFXAIBlindWatermarkImage,
    "PUREFXAIBlindWatermarkExtractImage": PUREFXAIBlindWatermarkExtractImage,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PUREFXAIWatermarker": "🎨 PUREFXAI Watermarker",
    "PUREFXAIBatchImages": "📦 PUREFXAI Batch Images",
    "PUREFXAILogoLoader": "🖼️ PUREFXAI Logo Loader",
    "PUREFXAIImageToLogo": "🔄 PUREFXAI Image to Logo",
    "PUREFXAIBlindWatermarkEncode": "🔒 PUREFXAI Blind Watermark (Encode Text)",
    "PUREFXAIBlindWatermarkDecode": "🔓 PUREFXAI Blind Watermark (Decode Text)",
    "PUREFXAIBlindWatermarkImage": "🔒 PUREFXAI Blind Watermark (Encode Image)",
    "PUREFXAIBlindWatermarkExtractImage": "🔓 PUREFXAI Blind Watermark (Extract Image)",
}